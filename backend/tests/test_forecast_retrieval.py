"""KHOAI-163: retrieval, and stock alerts reading published forecasts."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session

from app.alert_forecasts import month_end, next_period
from app.forecast_store import get_forecasts, save_forecasts
from app.models import Product, Shop

from test_forecast_store import NOW, row, shop_db  # noqa: F401  (fixture)


def ids(db):
    return {sku: product_id for sku, product_id in db.query(Product.sku, Product.product_id)}


def test_retrieves_by_product_month_and_status(shop_db):
    db, shop_id = shop_db
    save_forecasts(db, shop_id, [
        row("A"), row("B", 2.0, "FALLBACK"), row("C", None, "UNAVAILABLE"), row("A", 9.0, month="2027-02"),
    ], NOW)
    product = ids(db)

    one = get_forecasts(db, shop_id, "2027-01", [product["A"]])
    assert list(one) == [product["A"]] and one[product["A"]].predicted_quantity == Decimal("5.00")

    everything = get_forecasts(db, shop_id, "2027-01")
    assert {f.status for f in everything.values()} == {"REGULAR", "FALLBACK", "UNAVAILABLE"}
    assert everything[product["C"]].predicted_quantity is None
    assert get_forecasts(db, shop_id, "2027-02")[product["A"]].predicted_quantity == Decimal("9.00")


def test_missing_forecasts_are_absent(shop_db):
    db, shop_id = shop_db
    save_forecasts(db, shop_id, [row("A")], NOW)
    product = ids(db)
    assert get_forecasts(db, shop_id, "2027-03") == {}
    assert get_forecasts(db, shop_id, "2027-01", [product["B"], uuid4()]) == {}
    assert get_forecasts(db, shop_id, "2027-01", []) == {}


def test_other_shop_sees_nothing(shop_db):
    db, shop_id = shop_db
    save_forecasts(db, shop_id, [row("A")], NOW)
    other = uuid4()
    db.add(Shop(shop_id=other, name="Other"))
    db.flush()
    assert get_forecasts(db, other, "2027-01", [ids(db)["A"]]) == {}


def test_expiry_is_the_end_of_the_month_in_shop_time():
    assert month_end("2027-01") == datetime(2027, 1, 31, 17, tzinfo=timezone.utc)
    assert month_end("2026-12") == datetime(2026, 12, 31, 17, tzinfo=timezone.utc)


def test_alerts_use_published_forecasts(sales_ctx):
    client, engine, shop, product = sales_ctx
    now = datetime.now(timezone.utc)

    def publish(quantity, status="REGULAR"):
        with Session(engine) as db, db.begin():
            sku = db.get(Product, product).sku
            save_forecasts(db, shop, [row(sku, quantity, status, next_period(now))], now - timedelta(minutes=1))

    def alert():
        items = client.get("/api/v1/alerts").json()["items"]
        return next((item for item in items if item["product_id"] == str(product)), None)

    client.post(f"/api/v1/inventory/{product}/adjustments",
                json={"adjustment_type": "set", "quantity": 50, "reason": "Stocktake"})
    publish(10)
    assert alert()["display_state"] == "OVERSTOCK"
    publish(100)                       # a new forecast alone clears the alert
    assert alert() is None
    publish(10, "FALLBACK")
    assert alert()["forecast_quality"] == "LIMITED_DATA"
    publish(None, "UNAVAILABLE")
    assert alert()["display_state"] == "OVERSTOCK_UNAVAILABLE"
