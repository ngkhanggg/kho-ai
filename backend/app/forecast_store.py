"""Save and retrieve monthly demand forecasts. Saving again updates the same product-month rows."""
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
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


ID_BATCH = 5000


@dataclass(frozen=True)
class StoredForecast:
    product_id: UUID
    forecast_month: str  # "YYYY-MM"
    predicted_quantity: Decimal | None  # None only when UNAVAILABLE
    method: str
    status: str  # REGULAR, FALLBACK or UNAVAILABLE
    reason: str | None
    run_at: datetime


def get_forecasts(
    db: Session, shop_id: UUID, month: str, product_ids: Collection[UUID] | None = None
) -> dict[UUID, StoredForecast]:
    """Forecasts of one shop for one month, keyed by product.

    product_ids=None returns every saved product. A product without a saved
    forecast is absent from the result; treat it as unavailable.
    """
    query = select(*DemandForecast.__table__.columns).where(
        DemandForecast.shop_id == shop_id,
        DemandForecast.forecast_month == date.fromisoformat(f"{month}-01"),
    )
    if product_ids is None:
        queries = [query]
    else:
        ids = list(product_ids)
        queries = [
            query.where(DemandForecast.product_id.in_(ids[start:start + ID_BATCH]))
            for start in range(0, len(ids), ID_BATCH)
        ]

    found = {}
    for statement in queries:
        for row in db.execute(statement):
            run_at = row.run_at if row.run_at.tzinfo else row.run_at.replace(tzinfo=timezone.utc)
            found[row.product_id] = StoredForecast(
                row.product_id, month, row.predicted_quantity,
                row.method, row.status, row.reason, run_at,
            )
    return found