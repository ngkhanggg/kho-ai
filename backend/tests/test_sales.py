from urllib import response
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.main import app
from app.models import InventoryItem, Product, SaleItem, SalesRecord, Shop, User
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
        product_id = uuid.UUID(int=1)  # Use a fixed UUID for the product for consistency in tests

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

"""
The 3 tests below are designed to validate the sales recording functionality of the application.
They ensure that the sales endpoint behaves correctly under various scenarios, including authentication requirements, valid sale recording, and error handling for insufficient stock and empty sales.
(KHOAI-56)[https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-56]
"""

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

"""
(KHOAI-58)[https://rmit-ngkhanggg.atlassian.net/jira/browse/KHOAI-58]
"""
def test_sale_rolls_back_when_second_product_has_insufficient_stock(sales_ctx):
    client, engine, shop_id, product_id1 = sales_ctx

    # Seed product B with the same shop, and then
    # attempt to record a sale with product A and product B, where product B has insufficient stock.
    product_id2 = uuid.UUID(int=2)  # Use a fixed UUID for product B for consistency in tests
    with Session(engine) as db:
        # Create product B with a stock quantity of 3
        db.add(
            Product(
                product_id=product_id2,
                shop_id=shop_id,
                product_name="Please don't kill me",
                sku="PLEASEDONTKILLME",
                product_category="Physical",
                unit_price=Decimal("15000.00"),
            )
        )
        db.add(
            InventoryItem(
                product_id=product_id2,
                shop_id=shop_id,
                stock_quantity=3,  # Only 3 in stock
            )
        )
        db.commit()

    response = client.post(
        "/api/v1/sales",
        json={
            "items": [
                {
                    "product_id": str(product_id1),
                    "quantity": 2,
                    "selling_price": "12500.00",
                },
                {
                    "product_id": str(product_id2),
                    "quantity": 5,  # More than available stock for product B
                    "selling_price": "15000.00",
                }
            ]
        },
    )

    assert response.status_code == 400  # Bad Request
    assert response.json()["detail"] == "Stock quantity cannot be negative"
    # Assert that the stock quantity for product A remains unchanged (2 units sold should not have been deducted)
    with Session(engine) as db:
        stock_a = db.get(InventoryItem, product_id1)
        stock_b = db.get(InventoryItem, product_id2)

        assert stock_a is not None
        assert stock_b is not None
        assert stock_a.stock_quantity == 10  # Original stock quantity for product A
        assert stock_b.stock_quantity == 3  # Original stock quantity for product B

        for model in (SalesRecord, SaleItem, InventoryAdjustment):
            assert db.scalars(select(model)).first() is None  # No records should have been created due to rollback

# Test that recording a successful sale with multiple items, deducts the correct stock quantities for each product,
# and that the sale record and sale items are created correctly in the database.
def test_record_sale_deducts_stock_and_record_history_for_each_product(sales_ctx):
    client, engine, shop_id, product_id1 = sales_ctx

    # Seed product B with the same shop
    product_id2 = uuid.UUID(int=2)  # Use a fixed UUID for product B for consistency in tests
    with Session(engine) as db:
        # Create product B with a stock quantity of 5
        db.add(
            Product(
                product_id=product_id2,
                shop_id=shop_id,
                product_name="Please don't kill me",
                sku="PLEASEDONTKILLME",
                product_category="Physical",
                unit_price=Decimal("15000.00"),
            )
        )
        db.add(
            InventoryItem(
                product_id=product_id2,
                shop_id=shop_id,
                stock_quantity=3,  # 3 in stock
            )
        )
        db.commit()

    response = client.post(
        "/api/v1/sales",
        json={
            "items": [
                {
                    "product_id": str(product_id1),
                    "quantity": 2,
                    "selling_price": "12500.00",
                },
                {
                    "product_id": str(product_id2),
                    "quantity": 3,
                    "selling_price": "15000.00",
                }
            ]
        },
    )

    assert response.status_code == 201  # Created
    data = response.json()
    assert data["shop_id"] == str(shop_id)
    assert len(data["items"]) == 2

    # Assert that the stock quantities have been deducted correctly
    with Session(engine) as db:
        stock_a = db.get(InventoryItem, product_id1)
        stock_b = db.get(InventoryItem, product_id2)

        assert stock_a is not None
        assert stock_b is not None
        assert stock_a.stock_quantity == 8  # Original stock quantity for product A was 10, sold 2
        assert stock_b.stock_quantity == 0  # Original stock quantity for product B was 3, sold 3

        # Assert that the sale record and sale items are created correctly
        sale_record = db.scalars(select(SalesRecord)).first()
        assert sale_record is not None
        assert sale_record.shop_id == shop_id

        sale_items = db.scalars(select(SaleItem).where(SaleItem.sale_id == sale_record.sale_id)).all()
        assert len(sale_items) == 2
        assert any(item.product_id == product_id1 and item.quantity == 2 for item in sale_items)
        assert any(item.product_id == product_id2 and item.quantity == 3 for item in sale_items)

        adjustments = db.scalars(
            select(InventoryAdjustment).where(InventoryAdjustment.shop_id == sale_record.shop_id)
        ).all()

        assert len(adjustments) == 2
        assert {
            entry.product_id: (
                entry.adjustment_type,
                entry.previous_quantity,
                entry.quantity_change,
                entry.new_quantity,
            )
            for entry in adjustments
        } == {
            product_id1: ("decrease", 10, -2, 8),
            product_id2: ("decrease", 3, -3, 0),
        }

# Given that A and B are sufficiently stocked,
# simulate DB error when recording InventoryAdjustment for product B
# API returns 500, and stock quantity for product A is rolled back to original value.
def test_record_sale_rolls_back_on_inventory_adjustment_error(sales_ctx, monkeypatch):
    client, engine, shop_id, product_id1 = sales_ctx

    # Seed product B with the same shop
    product_id2 = uuid.UUID(int=2)  # Use a fixed UUID for product B for consistency in tests
    with Session(engine) as db:
        # Create product B with a stock quantity of 5
        db.add(
            Product(
                product_id=product_id2,
                shop_id=shop_id,
                product_name="Please don't kill me",
                sku="PLEASEDONTKILLME",
                product_category="Physical",
                unit_price=Decimal("15000.00"),
            )
        )
        db.add(
            InventoryItem(
                product_id=product_id2,
                shop_id=shop_id,
                stock_quantity=5,  # 5 in stock
            )
        )
        db.commit()

    failed_product = []
    orginal_add = Session.add

    def add_with_error(self, instance, *args, **kwargs):
        if isinstance(instance, InventoryAdjustment) and instance.product_id == product_id2:
            failed_product.append(instance.product_id)
            raise RuntimeError("Simulated inventory adjustment error for product B")
        return orginal_add(self, instance, *args, **kwargs)

    monkeypatch.setattr(Session, "add", add_with_error)

    payload = {
        "items": [
            {
                "product_id": str(product_id1),
                "quantity": 2,
                "selling_price": "12500.00",
            },
            {
                "product_id": str(product_id2),
                "quantity": 3,
                "selling_price": "15000.00",
            },
        ]
    }

    with TestClient(app, raise_server_exceptions=False) as error_client:
        response = error_client.post("/api/v1/sales", json=payload)

    assert failed_product == [product_id2]
    assert response.status_code == 500

    # Assert that the stock quantities have been rolled back to original values
    with Session(engine) as db:
        stock_a = db.get(InventoryItem, product_id1)
        stock_b = db.get(InventoryItem, product_id2)

        assert stock_a is not None
        assert stock_b is not None
        assert stock_a.stock_quantity == 10  # Original stock quantity for product A
        assert stock_b.stock_quantity == 5   # Original stock quantity for product B

        # Assert that no sale record or sale items were created due to rollback
        for model in (SalesRecord, SaleItem, InventoryAdjustment):
            assert db.scalars(select(model)).first() is None  # No records should have been created due to rollback
