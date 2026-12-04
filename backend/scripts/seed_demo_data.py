import json
from argparse import ArgumentParser
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import make_engine
from app.models import InventoryAdjustment, InventoryItem, Product, Shop, User
from app.security import hash_password, verify_password

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "KhoAI-Demo-2026!"
DEMO_USER_ID = UUID("5b77f9d0-3466-49cd-9b8c-af43fb5d9906")
TRANSACTION_TYPES = {
    "STOCK_IN": "increase",
    "STOCK_OUT": "decrease",
    "STOCK_CORRECTION": "set",
}


def read_product_data(data_dir: Path, sku: str):
    import pyarrow.parquet as pq

    filters = [("sku", "=", sku)]
    products = pq.read_table(data_dir / "products.parquet", filters=filters).to_pylist()
    history = pq.read_table(
        data_dir / "inventory_transactions.parquet", filters=filters
    ).to_pylist()
    stock_rows = pq.read_table(data_dir / "inventory.parquet", filters=filters).to_pylist()

    if len(products) != 1 or len(stock_rows) != 1 or not history:
        raise ValueError(f"Incomplete seed data for SKU {sku}")

    for row in history:
        row["created_at"] = row["created_at"].isoformat()

    return {
        "sku": sku,
        "product": products[0],
        "stock_quantity": stock_rows[0]["quantity"],
        "history": history,
    }


def get_or_create_demo_shop(db: Session) -> UUID:
    # Serialize demo seeds even before the demo account exists.
    lock_key = int.from_bytes(DEMO_USER_ID.bytes[:8], "big", signed=True)
    db.execute(select(func.pg_advisory_xact_lock(lock_key)))

    user = db.scalar(select(User).where(func.lower(User.email) == DEMO_EMAIL))
    if user is not None:
        if user.user_id != DEMO_USER_ID or not verify_password(
            DEMO_PASSWORD, user.password_hash
        ):
            raise ValueError(f"{DEMO_EMAIL} is already in use by a different account")
        return user.shop_id

    shop = Shop(name="KhoAI Demo")
    db.add(shop)
    db.flush()
    db.add(
        User(
            user_id=DEMO_USER_ID,
            shop_id=shop.shop_id,
            full_name="KhoAI Demo Owner",
            email=DEMO_EMAIL,
            password_hash=hash_password(DEMO_PASSWORD),
        )
    )
    return shop.shop_id


def seed_products(db: Session, shop_id: UUID, batch):
    seeded = []
    skipped = []
    for entry in batch:
        sku = entry["sku"]
        existing_id = db.scalar(
            select(Product.product_id).where(
                Product.shop_id == shop_id,
                Product.sku == sku,
            )
        )
        if existing_id is not None:
            skipped.append(sku)
            continue

        source = entry["product"]
        product = Product(
            shop_id=shop_id,
            sku=sku,
            product_name=source["name"],
            product_category=source["category"],
            description=source["description"],
            unit_price=Decimal(str(source["unit_price"])).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            ),
            status=source["status"],
        )
        db.add(product)
        db.flush()
        product_id = product.product_id

        db.add(
            InventoryItem(
                product_id=product_id,
                shop_id=shop_id,
                stock_quantity=entry["stock_quantity"],
            )
        )
        db.flush()

        db.add_all(
            InventoryAdjustment(
                product_id=product_id,
                shop_id=shop_id,
                user_id=None,
                adjustment_type=TRANSACTION_TYPES[row["transaction_type"]],
                previous_quantity=row["previous_quantity"],
                quantity_change=row["quantity_change"],
                new_quantity=row["new_quantity"],
                reason=row["reason"],
                created_at=datetime.fromisoformat(row["created_at"]).replace(
                    tzinfo=timezone.utc
                ),
            )
            for row in entry["history"]
        )
        seeded.append((sku, product_id))

    return seeded, skipped


def main() -> None:
    parser = ArgumentParser(description="Seed KhoAI demo products")
    parser.add_argument("data_dir", type=Path, nargs="?")
    parser.add_argument("shop_id", type=UUID, nargs="?")
    parser.add_argument("skus", nargs="*", metavar="SKU")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    if args.data_dir is None:
        fixture = Path(__file__).with_name("demo_inventory.json")
        batch = json.loads(fixture.read_text(encoding="utf-8"))
        print(f"Demo account: {DEMO_EMAIL}")
    else:
        if args.shop_id is None or not args.skus:
            parser.error("provide DATA_DIR SHOP_ID SKU [SKU ...] to seed an existing shop")
        batch = [read_product_data(args.data_dir, sku) for sku in dict.fromkeys(args.skus)]
        print(f"Shop: {args.shop_id}")

    for entry in batch:
        print(
            f"{entry['sku']}: {entry['product']['name']}, "
            f"stock={entry['stock_quantity']}, history={len(entry['history'])}"
        )
    if not args.apply:
        return

    engine = make_engine()
    try:
        with Session(engine) as db, db.begin():
            shop_id = args.shop_id or get_or_create_demo_shop(db)
            shop = db.scalar(select(Shop).where(Shop.shop_id == shop_id).with_for_update())
            if shop is None:
                raise ValueError(f"Shop {shop_id} does not exist")
            seeded, skipped = seed_products(db, shop_id, batch)
    except ValueError as exc:
        parser.exit(1, f"Seed failed: {exc}\n")
    finally:
        engine.dispose()

    for sku in skipped:
        print(f"Skipped {sku}: already exists in this shop")
    for sku, product_id in seeded:
        print(f"Seeded {sku}. product_id={product_id}")
    if args.shop_id is None:
        print(f"Log in with {DEMO_EMAIL} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
