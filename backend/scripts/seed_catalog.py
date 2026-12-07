from collections.abc import Sequence
from pathlib import Path
from uuid import UUID

import pyarrow.parquet as pq
from sqlalchemy.orm import Session

from .seed_inventory import seed_history, seed_stock
from .seed_products import seed_products

BATCH_SIZE = 5000


class ImportCatalogSeed:
    def __init__(self, data_dir: Path, skus: Sequence[str] | None):
        filters = [("sku", "in", list(skus))] if skus else None
        products = pq.read_table(data_dir / "products_v2.parquet", filters=filters)
        stock_rows = pq.read_table(data_dir / "inventory.parquet", filters=filters)
        product_skus = set(products["sku"].to_pylist())
        stock_by_sku = dict(zip(stock_rows["sku"].to_pylist(), stock_rows["quantity"].to_pylist()))
        missing = set(skus or ()) - product_skus
        if missing:
            raise ValueError(f"SKU not found: {', '.join(sorted(missing))}")
        if (
            len(product_skus) != products.num_rows
            or len(stock_by_sku) != stock_rows.num_rows
            or product_skus != stock_by_sku.keys()
        ):
            raise ValueError("Products and stock snapshots must have one row for each SKU")

        history_path = data_dir / "inventory_transactions.parquet"
        if filters:
            history = pq.read_table(history_path, filters=filters)
            history_batches = history.to_batches(max_chunksize=BATCH_SIZE)
            history_count = history.num_rows
        else:
            history = pq.ParquetFile(history_path)
            history_batches = history.iter_batches(batch_size=BATCH_SIZE)
            history_count = history.metadata.num_rows

        self.products = products
        self.stock_by_sku = stock_by_sku
        self.history_batches = history_batches
        self.history_count = history_count

    def describe(self) -> str:
        return f"Source: {self.products.num_rows:,} products and {self.history_count:,} history rows."

    def run(self, db: Session, shop_id: UUID) -> str:
        print(self.describe())
        inserted_ids = {}
        for batch_ids in seed_products(db, shop_id, self.products, batch_size=BATCH_SIZE):
            seed_stock(db, shop_id, batch_ids, self.stock_by_sku)
            inserted_ids.update(batch_ids)

        adjustments = seed_history(db, shop_id, inserted_ids, self.history_batches)
        return (
            f"Imported {len(inserted_ids):,} products and {adjustments:,} history rows. "
            f"Skipped {self.products.num_rows - len(inserted_ids):,} existing SKUs."
        )
