from collections.abc import Iterator
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from pyarrow import Table
from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from app.models import Product


def seed_products(
    db: Session, shop_id: UUID, products: Table, *, batch_size: int
) -> Iterator[dict[str, UUID]]:
    existing_skus = set(db.scalars(select(Product.sku).where(Product.shop_id == shop_id)))
    for batch in products.to_batches(max_chunksize=batch_size):
        rows = [
            {
                "shop_id": shop_id,
                "sku": row["sku"],
                "image_object_key": f"hm/images/{row['sku'][:3]}/{row['sku']}.jpg",
                "product_name": row["name"],
                "product_category": row["category"],
                "description": row["description"],
                "unit_price": Decimal(str(row["unit_price"])).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                ),
                "status": row["status"],
            }
            for row in batch.to_pylist()
            if row["sku"] not in existing_skus
        ]
        if not rows:
            continue

        statement = insert(Product).returning(Product.sku, Product.product_id)
        yield dict(db.execute(statement, rows).tuples().all())
