"""Next-month forecasts used by stock alerts.

Published forecasts come from the database. Setting KHOAI_ALERT_FORECASTS to a
JSON file replaces them with controlled inputs for tests.
"""
import json
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field, StrictBool, ValidationError
from sqlalchemy.orm import Session

from app.forecast_store import get_forecasts

SHOP_TIMEZONE = timezone(timedelta(hours=7))


class Forecast(BaseModel):
    shop_id: UUID
    product_id: UUID
    period: str
    demand: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=24)
    run_at: AwareDatetime
    expires_at: AwareDatetime
    fallback: StrictBool


def next_period(now: datetime) -> str:
    local = now.astimezone(SHOP_TIMEZONE)
    return (local.replace(day=28) + timedelta(days=4)).strftime("%Y-%m")


def month_end(period: str) -> datetime:
    """A forecast expires when its month is over in shop time."""
    year, month = map(int, period.split("-"))
    return datetime(year + month // 12, month % 12 + 1, 1, tzinfo=SHOP_TIMEZONE)


def load_published(
    db: Session, shop_id: UUID, period: str, now: datetime, product_ids=None
) -> dict[UUID, Forecast]:
    expires_at = month_end(period)
    return {
        product_id: Forecast(
            shop_id=shop_id, product_id=product_id, period=period,
            demand=stored.predicted_quantity, run_at=stored.run_at,
            expires_at=expires_at, fallback=stored.status == "FALLBACK",
        )
        for product_id, stored in get_forecasts(db, shop_id, period, product_ids).items()
        if stored.status != "UNAVAILABLE" and stored.run_at <= now < expires_at
    }


def load_forecasts(db: Session, shop_id: UUID, period: str, now: datetime, product_ids=None) -> dict[UUID, Forecast]:
    path = os.getenv("KHOAI_ALERT_FORECASTS")
    if not path:
        return load_published(db, shop_id, period, now, product_ids)
    try:
        rows = json.loads(Path(path).read_text(), parse_float=Decimal)
    except (OSError, ValueError):
        return {}
    if not isinstance(rows, list):
        return {}

    latest: dict[UUID, Forecast] = {}
    for row in rows:
        try:
            forecast = Forecast.model_validate(row)
        except ValidationError:
            continue
        if forecast.shop_id != shop_id or forecast.period != period:
            continue
        if not forecast.run_at <= now < forecast.expires_at:
            continue
        previous = latest.get(forecast.product_id)
        if previous is None or forecast.run_at > previous.run_at:
            latest[forecast.product_id] = forecast
    return latest
