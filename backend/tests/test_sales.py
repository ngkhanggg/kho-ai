from urllib import response
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.main import app
from app.models import InventoryItem, Product, Shop, User
from app.sessions import AccessSession, require_active_session

from app.inventory_router import get_inventory_repo
from app.main import app
from app.sessions import AccessSession, require_active_session
from app.db import Base, make_engine
from app.models import InventoryItem, Shop, User , Product, InventoryAdjustment
from app.db import Base,get_db

@pytest.fixture
def sales_ctx(tmp_path, monkeypatch):
    DATABASE_URL = f"sqlite:///{tmp_path}/test.db"
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)

    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    try:
        Base.metadata.create_all(engine) # Create tables in the test database

        # Seed the database with a shop, user, and product
        shop_id = uuid.uuid4()
        user_id = uuid.uuid4()
        product_id = uuid.uuid4()

        # Create a session for the user
        with Session(engine) as db:
            # Create a shop
            db.add(Shop(shop_id=shop_id, name="Test Shop"))
            db.flush()  # Flush to get the shop_id if needed

            db.add(
                User(
                    user_id=user_id,
                    shop_id=shop_id,
                    full_name="Test User",
                    email="owner@khoai.vn",
                    password_hash="unused_in_test",
                )
            )
            db.add(
                Product(
                    product_id=product_id,
                    shop_id=shop_id,
                    product_name="Kill me",
                    sku="KILLME",
                    product_category="Physical",
                    unit_price=Decimal("12500.00"),
                )
            )
            db.add(
                InventoryItem(
                    product_id=product_id,
                    shop_id=shop_id,
                    stock_quantity=10,
                )
            )
            db.commit()  # Commit the changes to the database

        session = AccessSession(
            sub=user_id,
            shop_id=shop_id,
            email="owner@khoai.vn",
            jti=uuid.uuid4(),
            exp=datetime.now(timezone.utc) + timedelta(hours=1),
        )

        # Override the dependencies in the FastAPI app to use the test database and session
        monkeypatch.setitem(
            app.dependency_overrides, require_active_session, lambda: session
        )
        with TestClient(app) as client:
            yield client, engine, shop_id, product_id  # Provide the test client, engine, shop_id, and product_id to the test
    finally:
        engine.dispose()  # Dispose the engine after the test


# Test that recording a sale requires authentication
def test_record_sale_requires_authentication():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/sales",
            json={
                "items": [
                        {
                            "product_id": str(uuid.uuid4()),
                            "quantity": 1,
                            "selling_price": "12500.00",
                        }
                    ]
            },
        )

    assert response.status_code == 401 # Unauthorized, since no session is provided

# Valid sale recording test should return 201
def test_record_sale_valid(sales_ctx):
    client, engine, shop_id, product_id = sales_ctx
    response = client.post(
        "/api/v1/sales",
        json={
            "items": [
                {
                    "product_id": str(product_id),
                    "quantity": 2,
                    "selling_price": "12500.00",
                }
            ]
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["shop_id"] == str(shop_id)
    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == str(product_id)
    assert data["items"][0]["quantity"] == 2
    assert data["items"][0]["selling_price"] == "12500.00"

# Test that recording a sale with insufficient stock returns 400.
def test_record_sale_insufficient_stock(sales_ctx):
    client, engine, shop_id, product_id = sales_ctx
    response = client.post(
        "/api/v1/sales",
        json={
            "items": [
                {
                    "product_id": str(product_id),
                    "quantity": 15,  # More than available stock
                    "selling_price": "12500.00",
                }
            ]
        },
    )

    assert response.status_code == 400  # Bad Request
    assert response.json()["detail"] == "Stock quantity cannot be negative"

# Test that an empty sale (no items) returns a 422 error
def test_record_sale_empty_items(sales_ctx):
    client, engine, shop_id, product_id = sales_ctx
    response = client.post(
        "/api/v1/sales",
        json={
            "items": []  # No items in the sale
        },
    )

    assert response.status_code == 422  # Unprocessable Entity
    assert "items" in response.json()["detail"][0]["loc"]  # Check that the error is related to the 'items' field
