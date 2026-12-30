import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.alert_forecasts import next_period
from app.alert_router import AlertSnapshot
from app.main import app
from app.models import InventoryItem, StockAlert
from app.sessions import require_active_session
from app.stock_alerts import classify

ALERTS = "/api/v1/alerts"
FIXTURES = json.loads((Path(__file__).parent / "fixtures/KHOAI-87-fixtures.json").read_text())


@pytest.mark.parametrize("quantity, threshold, demand, expected", [
    (0, 3, 100, "OUT_OF_STOCK"),
    (2, 3, 100, "LOW_STOCK"),
    (3, 3, 100, "LOW_STOCK"),
    (4, 3, 100, "NORMAL"),
    (119, 3, 100, "NORMAL"),
    (120, 3, 100, "NORMAL"),
    (121, 3, 100, "OVERSTOCK"),
    (4, 3, 0, "OVERSTOCK"),
    (4, 3, None, "OVERSTOCK_UNAVAILABLE"),
    (3, 3, None, "LOW_STOCK"),
    (120, 3, "99.9", "OVERSTOCK"),
    (1, 0, 0, "OVERSTOCK"),
    (1, 0, None, "OVERSTOCK_UNAVAILABLE"),
    (None, 3, 100, "STOCK_UNKNOWN"),
])
def test_classification(quantity, threshold, demand, expected):
    value = None if demand is None else Decimal(demand)
    assert classify(quantity, threshold, value)[1] == expected


def test_forecast_month_rollover():
    assert next_period(datetime(2026, 11, 30, 17, tzinfo=timezone.utc)) == "2027-01"


def test_auth_required():
    with TestClient(app) as client:
        assert client.get(ALERTS).status_code == 401
        assert client.patch(f"{ALERTS}/{uuid4()}/acknowledge").status_code == 401


@pytest.fixture
def feed(sales_ctx, tmp_path, monkeypatch):
    _, _, shop, product = sales_ctx
    now = datetime.now(timezone.utc)
    path = tmp_path / "feed.json"
    monkeypatch.setenv("KHOAI_ALERT_FORECASTS", str(path))
    row = dict(
        shop_id=str(shop), product_id=str(product), period=next_period(now),
        run_at=(now - timedelta(minutes=1)).isoformat(),
        expires_at=(now + timedelta(days=1)).isoformat(), fallback=False, demand="100",
    )

    def publish(*changes):
        path.write_text(json.dumps([{**row, **fields} for fields in changes]))

    publish({})
    return publish


def adjust(client, product, quantity):
    response = client.post(f"/api/v1/inventory/{product}/adjustments", json={
        "adjustment_type": "set", "quantity": quantity, "reason": "Stocktake",
    })
    assert response.status_code == 201, response.text


def snapshot(client):
    response = client.get(ALERTS)
    assert response.status_code == 200
    return response.json()


def test_sale_ack_recovery_type_change_and_archival(sales_ctx, feed):
    client, engine, _, product = sales_ctx
    sale = {"product_id": str(product), "quantity": 7, "selling_price": "1.00"}
    assert client.post("/api/v1/sales", json={"items": [sale]}).status_code == 201
    with Session(engine) as db:
        alert_id = str(db.scalars(select(StockAlert.alert_id)).one())
    actual = snapshot(client)
    expected = FIXTURES["response"]
    assert actual["counts"] == expected["counts"]
    item = actual["items"][0]
    assert item == {**expected["items"][0], "alert_id": alert_id,
                    "product_id": str(product),
                    "forecast_period": next_period(datetime.now(timezone.utc))}
    ack = f"{ALERTS}/{alert_id}/acknowledge"
    for _ in range(2):
        assert client.patch(ack).status_code == 204
        assert snapshot(client)["counts"]["unread"] == 0
    for q in (2, 0):
        adjust(client, product, q)
        current = snapshot(client)["items"][0]
        assert current["alert_id"] == alert_id and current["acknowledged"]
    assert current["display_state"] == "OUT_OF_STOCK"
    adjust(client, product, 4)
    assert snapshot(client)["items"] == []
    adjust(client, product, 3)
    recurrent = snapshot(client)["items"][0]
    assert recurrent["alert_id"] != alert_id and not recurrent["acknowledged"]
    assert client.patch(ack).status_code == 404
    assert client.patch(f"{ALERTS}/{recurrent['alert_id']}/acknowledge").status_code == 204
    adjust(client, product, 121)
    assert snapshot(client)["counts"] == {"low_stock": 0, "overstock": 1, "unread": 1}
    assert client.delete(f"/api/v1/products/{product}").status_code == 204
    assert snapshot(client)["items"] == []
    with Session(engine) as db:
        assert db.scalar(select(StockAlert).where(StockAlert.resolved_at.is_(None))) is None


def test_threshold_edits_and_sell_through(sales_ctx, feed):
    client, _, _, product = sales_ctx
    url = f"/api/v1/products/{product}"
    adjust(client, product, 3)
    assert snapshot(client)["items"][0]["reorder_threshold"] == 3
    for value in (-1, 2.5, True):
        assert client.patch(url, json={"reorder_threshold": value}).status_code == 422
    assert client.patch(url, json={"reorder_threshold": 0}).json()["reorder_threshold"] == 0
    assert client.patch(url, json={"description": "Final sale"}).json()["reorder_threshold"] == 0
    for q in (3, 2, 1):
        adjust(client, product, q)
        assert snapshot(client)["items"] == []
    adjust(client, product, 0)
    assert snapshot(client)["items"][0]["display_state"] == "OUT_OF_STOCK"
    adjust(client, product, 2)
    assert client.patch(url, json={"reorder_threshold": None}).json()["reorder_threshold"] is None
    feed({"demand": 0})
    assert snapshot(client)["items"][0]["reason_code"] == "LOW_STOCK_PRIORITY"


def test_forecast_selection_quality_and_outage(sales_ctx, feed):
    client, _, _, product = sales_ctx
    adjust(client, product, 121)
    feed({"fallback": True})
    first = snapshot(client)["items"][0]
    assert first["forecast_quality"] == "LIMITED_DATA"
    assert client.patch(f"{ALERTS}/{first['alert_id']}/acknowledge").status_code == 204
    feed()
    assert snapshot(client)["items"][0]["display_state"] == "OVERSTOCK_UNAVAILABLE"
    feed({})
    new = snapshot(client)["items"][0]
    assert new["alert_id"] != first["alert_id"] and not new["acknowledged"]
    feed({"demand": 110}, {"run_at": "2020-01-01T00:00:00Z"})
    assert snapshot(client)["items"] == []
    for variation in ({"demand": -1}, {"shop_id": str(uuid4())}, {"product_id": str(uuid4())},
                      {"period": "2000-01"}, {"expires_at": "2000-01-01T00:00:00Z"}):
        feed(variation)
        assert snapshot(client)["items"][0]["forecast_quality"] == "UNAVAILABLE"
    adjust(client, product, 3)
    assert snapshot(client)["counts"]["low_stock"] == 1


def test_unknown_stock_and_isolation(sales_ctx, feed, monkeypatch):
    client, engine, shop, product = sales_ctx
    adjust(client, product, 2)
    alert_id = snapshot(client)["items"][0]["alert_id"]
    ack = f"{ALERTS}/{alert_id}/acknowledge"
    assert client.patch(ack).status_code == 204
    session = app.dependency_overrides[require_active_session]()
    with monkeypatch.context() as patch:
        other = session.model_copy(update={"shop_id": uuid4()})
        patch.setitem(app.dependency_overrides, require_active_session, lambda: other)
        assert snapshot(client)["items"] == []
        assert client.patch(ack).status_code == 404
    with Session(engine) as db:
        db.delete(db.get(InventoryItem, product))
        db.commit()
    suspended = snapshot(client)
    assert suspended["items"][0]["display_state"] == "STOCK_UNKNOWN"
    assert sum(suspended["counts"].values()) == 0
    assert client.patch(ack).status_code == 404
    with Session(engine) as db:
        db.add(InventoryItem(shop_id=shop, product_id=product, stock_quantity=2))
        db.commit()
    restored = snapshot(client)["items"][0]
    assert restored["alert_id"] == alert_id and restored["acknowledged"]

def test_frontend_fixture_matches_snapshot_schema():
    mock = AlertSnapshot.model_validate(FIXTURES["mock_snapshot"])
    assert mock.counts.unread == sum(item.acknowledged is False for item in mock.items)
    assert mock.counts.low_stock == sum(item.alert_type == "LOW_STOCK" for item in mock.items)
    assert mock.counts.overstock == sum(item.alert_type == "OVERSTOCK" for item in mock.items)
