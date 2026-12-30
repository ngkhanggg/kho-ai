"""KHOAI-164: generate, save and retrieve without touching sales or stock.

Needs the data-science requirements (LightGBM). Skipped where they are absent,
for example inside the backend container.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy import func, select

pytest.importorskip("lightgbm")
DATA_SCIENCE = Path(__file__).resolve().parents[2] / "data-science"
if not (DATA_SCIENCE / "forecasting.py").exists():
    pytest.skip("data-science folder not available", allow_module_level=True)
sys.path.insert(0, str(DATA_SCIENCE))

import forecasting as fc  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from app.forecast_store import get_forecasts, save_forecasts  # noqa: E402
from app.models import DemandForecast, InventoryItem, Product, SaleItem, SalesRecord  # noqa: E402

from test_forecast_store import shop_db  # noqa: E402,F401  (fixture)


def generate():
    random = np.random.default_rng(0)
    days = pd.date_range("2025-06-01", "2026-12-31")
    daily = pd.concat([
        pd.DataFrame({"date": days, "sku": "A", "quantity_sold": random.poisson(3, len(days)) + 1}),
        pd.DataFrame({"date": days[-45:], "sku": "B", "quantity_sold": 2}),
    ], ignore_index=True)
    products = pd.DataFrame({"sku": ["A", "B", "C"], "category": "top"})
    regular = fc.regular_forecast(daily, products, "2026-12", method="LIGHTGBM")
    return fc.all_forecasts(daily, products, "2026-12", regular).to_dict("records")


def counts(db):
    return [db.scalar(select(func.count()).select_from(model))
            for model in (InventoryItem, SalesRecord, SaleItem)]


def test_generate_save_regenerate_retrieve(shop_db):
    db, shop_id = shop_db
    before = counts(db)

    for _ in range(2):
        saved = save_forecasts(db, shop_id, generate(), datetime.now(timezone.utc))
        assert saved == (3, 0)

    product = dict(db.execute(select(Product.sku, Product.product_id)).tuples().all())
    found = get_forecasts(db, shop_id, "2027-01")
    assert [found[product[s]].status for s in "ABC"] == ["REGULAR", "FALLBACK", "UNAVAILABLE"]
    assert db.scalar(select(func.count()).select_from(DemandForecast)) == 3
    assert counts(db) == before
