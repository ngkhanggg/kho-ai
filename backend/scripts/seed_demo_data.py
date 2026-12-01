from argparse import ArgumentParser
from pathlib import Path
from uuid import UUID

import pyarrow.parquet as pq

parser = ArgumentParser(description="Seed KhoAI demo products")
parser.add_argument("data_dir", type=Path)
parser.add_argument("shop_id", type=UUID)
parser.add_argument("skus", nargs="+", metavar="SKU")
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

data_dir = args.data_dir
shop_id = args.shop_id


def read_product_data(data_dir: Path, sku: str):
    filters = [("sku", "=", sku)]

    products = pq.read_table(
        data_dir / "products.parquet", filters=filters
    ).to_pylist()
    history = pq.read_table(
        data_dir / "inventory_transactions.parquet", filters=filters
    ).to_pylist()
    stock_rows = pq.read_table(
        data_dir / "inventory.parquet", filters=filters
    ).to_pylist()

    if len(products) != 1 or len(stock_rows) != 1 or not history:
        raise ValueError(f"Incomplete seed data for SKU {sku}")

    return products[0], stock_rows[0]["quantity"], history


print("Shop:", shop_id)
batch = []
for sku in dict.fromkeys(args.skus):
    source, final_stock, history = read_product_data(data_dir, sku)
    batch.append((sku, source, final_stock, history))
    print(f"{sku}: {source['name']}, stock={final_stock}, history={len(history)}")

if args.apply:
    from datetime import timezone
    from decimal import Decimal, ROUND_HALF_UP

    from sqlalchemy import select
    from sqlalchemy.orm import Session

    from app.db import make_engine
    from app.models import InventoryAdjustment, InventoryItem, Product, Shop

    transaction_types = {
        "STOCK_IN": "increase",
        "STOCK_OUT": "decrease",
        "STOCK_CORRECTION": "set",
    }

    seeded: list[tuple[str, UUID]] = []
    engine = make_engine()
    try:
        with Session(engine) as db, db.begin():
            if db.get(Shop, shop_id) is None:
                raise ValueError(f"Shop {shop_id} does not exist")

            for sku, source, final_stock, history in batch:
                existing_id = db.scalar(
                    select(Product.product_id).where(
                        Product.shop_id == shop_id,
                        Product.sku == sku,
                    )
                )
                if existing_id is not None:
                    print(f"Skipped {sku}: already exists in this shop")
                    continue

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
                        stock_quantity=final_stock,
                    )
                )
                db.flush()

                db.add_all([
                    InventoryAdjustment(
                        product_id=product_id,
                        shop_id=shop_id,
                        user_id=None,
                        adjustment_type=transaction_types[row["transaction_type"]],
                        previous_quantity=row["previous_quantity"],
                        quantity_change=row["quantity_change"],
                        new_quantity=row["new_quantity"],
                        reason=row["reason"],
                        created_at=row["created_at"].replace(tzinfo=timezone.utc),
                    )
                    for row in history
                ])
                seeded.append((sku, product_id))
    finally:
        engine.dispose()

    for sku, product_id in seeded:
        print(f"Seeded {sku}. product_id={product_id}")
