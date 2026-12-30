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


@pytest.fixture
def sales_ctx(tmp_path, monkeypatch):
    monkeypatch.delenv("KHOAI_ALERT_FORECASTS", raising=False)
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
                    product_name="Cotton T-Shirt",
                    sku="TEE-01",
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
        engine.dispose()
