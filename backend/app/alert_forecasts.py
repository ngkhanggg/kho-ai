"""Controlled next-month forecast inputs for local integration and tests."""
import json
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field, StrictBool, ValidationError


class Forecast(BaseModel):
    shop_id: UUID
    product_id: UUID
    period: str
    demand: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=24)
    run_at: AwareDatetime
    expires_at: AwareDatetime
    fallback: StrictBool


def next_period(now: datetime) -> str:
    local = now.astimezone(timezone(timedelta(hours=7)))
    return (local.replace(day=28) + timedelta(days=4)).strftime("%Y-%m")


def load_forecasts(shop_id: UUID, period: str, now: datetime) -> dict[UUID, Forecast]:
    path = os.getenv("KHOAI_ALERT_FORECASTS")
    if not path:
        return {}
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
