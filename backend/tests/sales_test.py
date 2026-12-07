import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import Product, SaleItem, SalesRecord, Shop, User
from app.sessions import AccessSession, require_active_session


def test_sales_history_list_detail_and_filters():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, *_args):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        dbapi_connection.create_function("gen_random_uuid", 0, lambda: str(uuid.uuid4()))

    Base.metadata.create_all(engine)

    shop_id = uuid.uuid4()
    other_shop_id = uuid.uuid4()
    user_id = uuid.uuid4()
    coffee_id = uuid.uuid4()
    tea_id = uuid.uuid4()
    other_prod_id = uuid.uuid4()

    d1 = datetime(2026, 12, 1, 9, 30, tzinfo=timezone.utc)
    d2 = datetime(2026, 12, 4, 15, 0, tzinfo=timezone.utc)

    with Session(engine) as seed:
        seed.add_all(
            [
                Shop(shop_id=shop_id, name="Main Shop"),
                Shop(shop_id=other_shop_id, name="Other Shop"),
            ]
        )
        seed.commit()

        seed.add(
            User(
                user_id=user_id,
                shop_id=shop_id,
                full_name="Lý Du Tuấn",
                email="tuan@khoai.vn",
                password_hash="hashed",
            )
        )
        seed.add_all(
            [
                Product(
                    product_id=coffee_id,
                    shop_id=shop_id,
                    product_name="Robusta Beans",
                    sku="COF-001",
                    product_category="Beverages",
                    unit_price=Decimal("100000.00"),
                ),
                Product(
                    product_id=tea_id,
                    shop_id=shop_id,
                    product_name="Matcha Powder",
                    sku="TEA-002",
                    product_category="Beverages",
                    unit_price=Decimal("150000.00"),
                ),
                Product(
                    product_id=other_prod_id,
                    shop_id=other_shop_id,
                    product_name="Other Item",
                    sku="OTH-999",
                    product_category="Other",
                    unit_price=Decimal("50000.00"),
                ),
            ]
        )
        seed.commit()

        sale_1 = SalesRecord(
            shop_id=shop_id,
            sale_date=d1,
            total_amount=Decimal("200000.00"),
            created_at=d1,
        )
        sale_2 = SalesRecord(
            shop_id=shop_id,
            sale_date=d2,
            total_amount=Decimal("400000.00"),
            created_at=d2,
        )
        other_sale = SalesRecord(
            shop_id=other_shop_id,
            sale_date=d2,
            total_amount=Decimal("50000.00"),
            created_at=d2,
        )
        seed.add_all([sale_1, sale_2, other_sale])
        seed.commit()
        seed.refresh(sale_1)
        seed.refresh(sale_2)
        seed.refresh(other_sale)

        seed.add_all(
            [
                SaleItem(
                    sale_id=sale_1.sale_id,
                    product_id=coffee_id,
                    quantity=2,
                    selling_price=Decimal("100000.00"),
                    subtotal=Decimal("200000.00"),
                ),
                SaleItem(
                    sale_id=sale_2.sale_id,
                    product_id=coffee_id,
                    quantity=1,
                    selling_price=Decimal("100000.00"),
                    subtotal=Decimal("100000.00"),
                ),
                SaleItem(
                    sale_id=sale_2.sale_id,
                    product_id=tea_id,
                    quantity=2,
                    selling_price=Decimal("150000.00"),
                    subtotal=Decimal("300000.00"),
                ),
                SaleItem(
                    sale_id=other_sale.sale_id,
                    product_id=other_prod_id,
                    quantity=1,
                    selling_price=Decimal("50000.00"),
                    subtotal=Decimal("50000.00"),
                ),
            ]
        )
        seed.commit()
        sale_1_id = sale_1.sale_id
        sale_2_id = sale_2.sale_id
        other_sale_id = other_sale.sale_id

    def override_get_db():
        with Session(engine) as session:
            yield session

    session = AccessSession(
        sub=user_id,
        shop_id=shop_id,
        email="tuan@khoai.vn",
        jti=uuid.uuid4(),
        exp=datetime.now(timezone.utc) + timedelta(hours=1),
    )

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[require_active_session] = lambda: session

    try:
        with TestClient(app) as client:
            # 1. List shop sales sorted DESC by default, isolated to session shop
            res = client.get("/api/v1/sales")
            assert res.status_code == 200
            rows = res.json()
            assert len(rows) == 2
            assert rows[0]["sale_id"] == sale_2_id
            assert rows[0]["item_count"] == 2
            assert Decimal(rows[0]["total_amount"]) == Decimal("400000.00")
            assert rows[1]["sale_id"] == sale_1_id
            assert rows[1]["item_count"] == 1

            # 2. Retrieve individual sale detail with associated products
            detail_res = client.get(f"/api/v1/sales/{sale_2_id}")
            assert detail_res.status_code == 200
            detail = detail_res.json()
            assert detail["sale_id"] == sale_2_id
            assert Decimal(detail["total_amount"]) == Decimal("400000.00")
            assert len(detail["items"]) == 2
            assert detail["items"][0]["product_name"] == "Robusta Beans"
            assert detail["items"][0]["sku"] == "COF-001"
            assert detail["items"][0]["quantity"] == 1
            assert Decimal(detail["items"][0]["selling_price"]) == Decimal("100000.00")
            assert Decimal(detail["items"][0]["subtotal"]) == Decimal("100000.00")
            assert detail["items"][1]["product_name"] == "Matcha Powder"
            assert detail["items"][1]["sku"] == "TEA-002"

            # 3. Date range filtering (supports naive + aware timestamps)
            filtered = client.get(
                "/api/v1/sales",
                params={
                    "start_date": "2026-12-03",
                    "end_date": "2026-12-05T23:59:59Z",
                },
            )
            assert filtered.status_code == 200
            assert len(filtered.json()) == 1
            assert filtered.json()[0]["sale_id"] == sale_2_id

            # 4. Empty list when no records match filters
            empty = client.get(
                "/api/v1/sales",
                params={
                    "start_date": "2026-12-10T00:00:00Z",
                    "end_date": "2026-12-12T00:00:00Z",
                },
            )
            assert empty.status_code == 200
            assert empty.json() == []

            # 5. Invalid date range returns 400
            bad_dates = client.get(
                "/api/v1/sales",
                params={
                    "start_date": "2026-12-10",
                    "end_date": "2026-12-01T00:00:00Z",
                },
            )
            assert bad_dates.status_code == 400

            # 6. Missing or cross-shop sale ID returns 404
            assert client.get("/api/v1/sales/999999").status_code == 404
            assert client.get(f"/api/v1/sales/{other_sale_id}").status_code == 404
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
def test_sales_endpoints_require_authentication():
    with TestClient(app) as client:
        assert client.get("/api/v1/sales").status_code == 401
        assert client.get("/api/v1/sales/1").status_code == 401