from collections.abc import Iterable
from datetime import timezone
from uuid import UUID

from pyarrow import RecordBatch
from sqlalchemy import delete, insert
from sqlalchemy.orm import Session

from app.models import InventoryAdjustment, InventoryItem, Product

TRANSACTION_TYPES = {
    "STOCK_IN": "increase",
    "STOCK_OUT": "decrease",
    "STOCK_CORRECTION": "set",
}


def seed_stock(
    db: Session, shop_id: UUID, product_ids: dict[str, UUID], stock_by_sku: dict[str, int]
) -> None:
    db.execute(
        insert(InventoryItem),
        [
            {
                "product_id": product_id,
                "shop_id": shop_id,
                "stock_quantity": stock_by_sku[sku],
            }
            for sku, product_id in product_ids.items()
        ],
    )


def seed_history(
    db: Session,
    shop_id: UUID,
    product_ids: dict[str, UUID],
    history_batches: Iterable[RecordBatch],
) -> int:
    if not product_ids:
        return 0

    adjustment_count = 0
    for batch in history_batches:
        adjustments = [
            {
                "product_id": product_ids[row["sku"]],
                "shop_id": shop_id,
                "adjustment_type": TRANSACTION_TYPES[row["transaction_type"]],
                "previous_quantity": row["previous_quantity"],
                "quantity_change": row["quantity_change"],
                "new_quantity": row["new_quantity"],
                "reason": row["reason"],
                "created_at": row["created_at"].replace(tzinfo=timezone.utc),
            }
            for row in batch.to_pylist()
            if row["sku"] in product_ids
        ]
        if adjustments:
            db.execute(insert(InventoryAdjustment), adjustments)
            adjustment_count += len(adjustments)
    return adjustment_count


class ClearInventorySeed:
    def run(self, db: Session, shop_id: UUID) -> str:
        # Deleting stock items also deletes their adjustment history.
        db.execute(delete(InventoryItem).where(InventoryItem.shop_id == shop_id))
        removed = db.execute(delete(Product).where(Product.shop_id == shop_id)).rowcount
        return (
            f"Cleared {removed:,} demo products and their stock and history. "
            "Demo login is still available."
        )
