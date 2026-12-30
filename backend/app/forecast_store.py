"""Save monthly demand forecasts. Saving again updates the same product-month rows."""
from collections.abc import Iterable, Mapping
from datetime import date, datetime
from decimal import Decimal
from math import isfinite
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session

from app.models import DemandForecast, Product

KEY = ("shop_id", "product_id", "forecast_month")
UPDATED = ("predicted_quantity", "method", "status", "reason", "run_at")


def _clean(row: Mapping) -> dict:
    status = row["status"]
    quantity = row["predicted_quantity"]
    if quantity is not None and quantity != quantity:  # NaN from Parquet means "no value"
        quantity = None
    if status not in ("REGULAR", "FALLBACK", "UNAVAILABLE"):
        raise ValueError(f"unknown status: {status}")
    if (status == "UNAVAILABLE") != (quantity is None):
        raise ValueError(f"quantity does not match status {status} for SKU {row['sku']}")
    if quantity is not None and (not isfinite(quantity) or quantity < 0):
        raise ValueError(f"invalid quantity for SKU {row['sku']}: {quantity}")
    return {
        "forecast_month": date.fromisoformat(f"{row['forecast_month']}-01"),
        "predicted_quantity": None if quantity is None else Decimal(str(round(quantity, 2))),
        "method": row["method"],
        "status": status,
        "reason": row.get("reason") or None,
    }


def save_forecasts(
    db: Session, shop_id: UUID, rows: Iterable[Mapping], run_at: datetime
) -> tuple[int, int]:
    """Upsert forecasts for one shop and return (saved, skipped_unknown_skus).

    The caller owns the transaction. Any invalid row rejects the whole batch.
    """
    product_ids = dict(
        db.execute(select(Product.sku, Product.product_id).where(Product.shop_id == shop_id)).tuples().all()
    )
    records, seen, skipped = [], set(), 0
    for row in rows:
        record = _clean(row)
        key = (row["sku"], record["forecast_month"])
        if key in seen:
            raise ValueError(f"duplicate forecast for SKU {row['sku']}")
        seen.add(key)
        if row["sku"] not in product_ids:
            skipped += 1
            continue
        records.append(
            record | {"forecast_id": uuid4(), "shop_id": shop_id,
                      "product_id": product_ids[row["sku"]], "run_at": run_at}
        )

    if records:
        dialect = postgresql if db.get_bind().dialect.name == "postgresql" else sqlite
        statement = dialect.insert(DemandForecast.__table__)
        statement = statement.on_conflict_do_update(
            index_elements=list(KEY),
            set_={name: statement.excluded[name] for name in UPDATED},
        )
        db.execute(statement, records)
    return len(records), skipped
