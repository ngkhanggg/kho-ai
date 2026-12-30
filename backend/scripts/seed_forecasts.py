"""Load a forecast Parquet file into the database.

python -m scripts.publish_forecasts [FILE] [--shop-id UUID]
"""
from argparse import ArgumentParser
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import pyarrow.parquet as pq
from sqlalchemy.orm import Session

from app.db import make_engine
from app.forecast_store import save_forecasts

from .seed_demo_account import get_demo_shop, lock_shop

DEFAULT_FILE = Path(__file__).resolve().parents[2] / "data" / "processed" / "lgbm_regressor_all_forecasts.parquet"


def main() -> None:
    parser = ArgumentParser(description="Publish monthly demand forecasts")
    parser.add_argument("file", type=Path, nargs="?", default=DEFAULT_FILE)
    parser.add_argument("--shop-id", type=UUID, help="defaults to the demo shop")
    args = parser.parse_args()

    rows = pq.read_table(args.file).to_pylist()
    engine = make_engine()
    try:
        with Session(engine) as db, db.begin():
            shop_id = args.shop_id or get_demo_shop(db, create=False)
            if shop_id is None:
                parser.exit(1, "Demo shop does not exist. Seed the demo data first.\n")
            lock_shop(db, shop_id)
            saved, skipped = save_forecasts(db, shop_id, rows, datetime.now(timezone.utc))
    finally:
        engine.dispose()
    print(f"Saved {saved:,} forecasts, skipped {skipped:,} SKUs not in the shop.")


if __name__ == "__main__":
    main()
