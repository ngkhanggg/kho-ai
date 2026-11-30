from datetime import datetime, timedelta, timezone
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.inventory_router import get_inventory_repo
from app.main import app
from app.ports import InMemoryInventoryRepository
from app.sessions import AccessSession, require_active_session
from app.db import Base, make_engine
from app.models import InventoryItem, Shop


@pytest.fixture
def inventory_ctx():
    repo = InMemoryInventoryRepository()
    shop_id = uuid.uuid4()
    user_id = uuid.uuid4()
    product_id = uuid.uuid4()
    repo.seed_product(shop_id=shop_id, product_id=product_id, stock_quantity=10)

    session = AccessSession(
        sub=user_id,
        shop_id=shop_id,
        email="owner@khoai.vn",
        jti=uuid.uuid4(),
        exp=datetime.now(timezone.utc) + timedelta(hours=1),
    )

    app.dependency_overrides[get_inventory_repo] = lambda: repo
    app.dependency_overrides[require_active_session] = lambda: session

    with TestClient(app) as client:
        yield client, repo, user_id, product_id

    app.dependency_overrides.clear()


def test_list_and_get_inventory_for_shop(inventory_ctx):
    client, repo, _, product_id = inventory_ctx
    other_shop_product = uuid.uuid4()
    repo.seed_product(shop_id=uuid.uuid4(), product_id=other_shop_product, stock_quantity=50)

    list_res = client.get("/api/v1/inventory")
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) == 1
    assert items[0]["product_id"] == str(product_id)
    assert items[0]["stock_quantity"] == 10

    detail_res = client.get(f"/api/v1/inventory/{product_id}")
    assert detail_res.status_code == 200
    assert detail_res.json()["stock_quantity"] == 10

    cross_shop_res = client.get(f"/api/v1/inventory/{other_shop_product}")
    assert cross_shop_res.status_code == 404


def test_seed_rejects_negative_stock():
    repo = InMemoryInventoryRepository()
    with pytest.raises(ValueError, match="negative"):
        repo.seed_product(shop_id=uuid.uuid4(), product_id=uuid.uuid4(), stock_quantity=-1)


def test_read_inventory_with_default_repository(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/inventory.db")
    engine = make_engine()
    Base.metadata.create_all(engine)

    shop_id, other_shop_id = uuid.uuid4(), uuid.uuid4()
    product_id, other_product_id = uuid.uuid4(), uuid.uuid4()

    with Session(engine) as db:
        db.add_all([
            Shop(shop_id=shop_id, name="Test Shop"),
            Shop(shop_id=other_shop_id, name="Other Test Shop"),
        ])
        db.flush()  # Ensure shop IDs are generated before adding inventory items
        db.add_all([
            InventoryItem(shop_id=shop_id, product_id=product_id, stock_quantity=20),
            InventoryItem(shop_id=other_shop_id, product_id=other_product_id, stock_quantity=30),
        ])
        db.commit()
    engine.dispose()  # Close the engine to ensure the database is written to disk

    session = AccessSession(
        sub=uuid.uuid4(),
        shop_id=shop_id,
        email="owner@khoai.vn",
        jti=uuid.uuid4(),
        exp=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    # Stub authentication while keeping the app's default inventory repository.
    monkeypatch.setitem(app.dependency_overrides, require_active_session, lambda: session)

    with TestClient(app) as client:
        listing = client.get("/api/v1/inventory")
        detail = client.get(f"/api/v1/inventory/{product_id}")
        other = client.get(f"/api/v1/inventory/{other_product_id}")

    assert listing.status_code == detail.status_code == 200 # Ensure both requests succeeded
    assert listing.json() == [detail.json()] # Ensure the listing contains the detail
    assert detail.json()["product_id"] == str(product_id)
    assert detail.json()["stock_quantity"] == 20
    assert other.status_code == 404 # Ensure the other shop's product is not accessible


def test_increase_decrease_and_manual_set_record_history(inventory_ctx):
    client, _, user_id, product_id = inventory_ctx

    inc_res = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "increase", "quantity": 5, "reason": "Restock delivery"},
    )
    assert inc_res.status_code == 201
    assert inc_res.json()["previous_quantity"] == 10
    assert inc_res.json()["quantity_change"] == 5
    assert inc_res.json()["new_quantity"] == 15

    dec_res = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "decrease", "quantity": 3, "reason": "Damaged units"},
    )
    assert dec_res.status_code == 201
    assert dec_res.json()["quantity_change"] == -3
    assert dec_res.json()["new_quantity"] == 12

    set_res = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "set", "quantity": 8, "reason": "Cycle count correction"},
    )
    assert set_res.status_code == 201
    assert set_res.json()["previous_quantity"] == 12
    assert set_res.json()["quantity_change"] == -4
    assert set_res.json()["new_quantity"] == 8

    history_res = client.get(f"/api/v1/inventory/{product_id}/adjustments")
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 3
    assert history[0]["reason"] == "Cycle count correction"
    assert history[0]["user_id"] == str(user_id)


def test_negative_stock_and_invalid_inputs_rejected(inventory_ctx):
    client, _, _, product_id = inventory_ctx

    over_decrease = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "decrease", "quantity": 11, "reason": "Too large"},
    )
    assert over_decrease.status_code == 400
    assert "negative" in over_decrease.json()["detail"].lower()

    negative_set = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "set", "quantity": -1, "reason": "Invalid count"},
    )
    assert negative_set.status_code == 422

    blank_reason = client.post(
        f"/api/v1/inventory/{product_id}/adjustments",
        json={"adjustment_type": "increase", "quantity": 2, "reason": "   "},
    )
    assert blank_reason.status_code == 422
