from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base
from app.forecast_store import save_forecasts
from app.models import DemandForecast, Product, Shop

NOW = datetime(2026, 12, 31, tzinfo=timezone.utc)


@pytest.fixture
def shop_db():
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda conn, _: conn.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        shop_id = uuid4()
        db.add(Shop(shop_id=shop_id, name="Test"))
        db.flush()
        for sku in ("A", "B", "C"):
            db.add(Product(shop_id=shop_id, sku=sku, product_name=sku,
                           product_category="x", unit_price=Decimal("1")))
        db.flush()
        yield db, shop_id
    engine.dispose()


def row(sku, quantity=5.0, status="REGULAR", month="2027-01"):
    return {"sku": sku, "forecast_month": month, "predicted_quantity": quantity,
            "method": "LIGHTGBM", "status": status, "reason": ""}


def stored(db):
    return db.scalars(select(DemandForecast).join(Product, Product.product_id == DemandForecast.product_id)
                      .order_by(Product.sku)).all()


def test_saves_all_statuses(shop_db):
    db, shop_id = shop_db
    rows = [row("A"), row("B", 2.5, "FALLBACK"), row("C", float("nan"), "UNAVAILABLE")]
    assert save_forecasts(db, shop_id, rows, NOW) == (3, 0)
    a, b, c = stored(db)
    assert (a.predicted_quantity, a.forecast_month) == (Decimal("5.00"), date(2027, 1, 1))
    assert b.status == "FALLBACK"
    assert c.predicted_quantity is None


def test_saving_again_updates_instead_of_duplicating(shop_db):
    db, shop_id = shop_db
    save_forecasts(db, shop_id, [row("A")], NOW)
    save_forecasts(db, shop_id, [row("A", 9.0)], NOW)
    db.expire_all()
    assert [f.predicted_quantity for f in stored(db)] == [Decimal("9.00")]


def test_unknown_sku_is_skipped(shop_db):
    db, shop_id = shop_db
    assert save_forecasts(db, shop_id, [row("A"), row("ZZZ")], NOW) == (1, 1)


@pytest.mark.parametrize("bad", [
    row("B", -1.0),
    row("B", float("inf")),
    row("B", None, "REGULAR"),
    row("B", 1.0, "UNAVAILABLE"),
    row("B", 1.0, "OTHER"),
    row("B", month="2027-13"),
    row("A"),  # duplicate of the first row
])
def test_one_invalid_row_rejects_the_batch(shop_db, bad):
    db, shop_id = shop_db
    with pytest.raises(ValueError):
        save_forecasts(db, shop_id, [row("A"), bad], NOW)
    assert stored(db) == []


def test_database_rejects_unknown_product(shop_db):
    db, shop_id = shop_db
    db.add(DemandForecast(shop_id=shop_id, product_id=uuid4(), forecast_month=date(2027, 1, 1),
                          predicted_quantity=1, method="LIGHTGBM", status="REGULAR", run_at=NOW))
    with pytest.raises(IntegrityError):
        db.flush()
