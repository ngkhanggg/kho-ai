from datetime import datetime, timedelta, timezone
import uuid
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import create_engine,event
from sqlalchemy.pool import StaticPool

from app.inventory_router import get_inventory_repo
from app.main import app
from app.ports import InMemoryInventoryRepository
from app.sessions import AccessSession, require_active_session
from app.db import Base, make_engine
from app.models import InventoryItem, Shop, User , Product, InventoryAdjustment
from app.db import Base,get_db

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
def test_default_repository_adjust_stock_and_list_history():
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False},poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, *_args):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        dbapi_connection.create_function("gen_random_uuid", 0, lambda: str(uuid.uuid4()))

    Base.metadata.create_all(engine)

    shop_id = uuid.uuid4()
    user_id = uuid.uuid4()
    product_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    with Session(engine) as seed_session:
        seed_session.add(Shop(shop_id=shop_id, name="KhoAI Shop"))
        seed_session.add(
            User(
                user_id=user_id,
                shop_id=shop_id,
                full_name="Owner",
                email="owner@khoai.vn",
                password_hash="hashed",
            )
        )
        seed_session.commit()
        seed_session.add(
            InventoryItem(
                product_id=product_id,
                shop_id=shop_id,
                stock_quantity=10,
                updated_at=now,
            )
        )
        seed_session.commit()
    def override_get_db():
        with Session(engine) as session:
            yield session

    session = AccessSession(
        sub=user_id,
        shop_id=shop_id,
        email="owner@khoai.vn",
        jti=uuid.uuid4(),
        exp=datetime.now(timezone.utc) + timedelta(hours=1),
    )

    # Exercises default get_inventory_repo -> PostgreInventoryRepository
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[require_active_session] = lambda: session

    try:
        with TestClient(app) as client:
            post_res = client.post(
                f"/api/v1/inventory/{product_id}/adjustments",
                json={
                    "adjustment_type": "increase",
                    "quantity": 5,
                    "reason": "Restocked from supplier",
                },
            )
            assert post_res.status_code == 201
            created = post_res.json()
            assert created["previous_quantity"] == 10
            assert created["quantity_change"] == 5
            assert created["new_quantity"] == 15

            # Verify stock_quantity persisted in inventory_items
            item_res = client.get(f"/api/v1/inventory/{product_id}")
            assert item_res.status_code == 200
            assert item_res.json()["stock_quantity"] == 15

            # Verify history persisted in inventory_adjustments
            history_res = client.get(f"/api/v1/inventory/{product_id}/adjustments")
            assert history_res.status_code == 200
            history = history_res.json()
            assert len(history) == 1
            assert history[0]["reason"] == "Restocked from supplier"
            assert history[0]["new_quantity"] == 15

            # Verify negative stock is rejected and rolls back cleanly
            bad_res = client.post(
                f"/api/v1/inventory/{product_id}/adjustments",
                json={
                    "adjustment_type": "decrease",
                    "quantity": 99,
                    "reason": "Too much removed",
                },
            )
            assert bad_res.status_code == 400
            assert client.get(f"/api/v1/inventory/{product_id}").json()["stock_quantity"] == 15
            # Verify valid decrease and set operations
            dec_res = client.post(
                f"/api/v1/inventory/{product_id}/adjustments",
                json={
                    "adjustment_type": "decrease",
                    "quantity": 3,
                    "reason": "Damaged unit",
                },
            )
            assert dec_res.status_code == 201
            assert dec_res.json()["new_quantity"] == 12
            assert dec_res.json()["quantity_change"] == -3

            set_res = client.post(
                f"/api/v1/inventory/{product_id}/adjustments",
                json={
                    "adjustment_type": "set",
                    "quantity": 20,
                    "reason": "Physical stock count",
                },
            )
            assert set_res.status_code == 201
            assert set_res.json()["new_quantity"] == 20
            assert set_res.json()["quantity_change"] == 8

            # Verify missing product returns 404 on both routes
            missing_id = uuid.uuid4()
            assert (
                client.post(
                    f"/api/v1/inventory/{missing_id}/adjustments",
                    json={"adjustment_type": "increase", "quantity": 1, "reason": "Test"},
                ).status_code
                == 404
            )
            assert client.get(f"/api/v1/inventory/{missing_id}/adjustments").status_code == 404

            imported_id = uuid.uuid4()
            with Session(engine) as db, db.begin():
                db.add(
                    InventoryAdjustment(
                        adjustment_id=imported_id,
                        product_id=product_id,
                        shop_id=shop_id,
                        user_id=None,
                        adjustment_type="set",
                        previous_quantity=10,
                        quantity_change=0,
                        new_quantity=10,
                        reason="Imported demo history",
                        created_at=now - timedelta(days=1),
                    )
                )

            response = client.get(f"/api/v1/inventory/{product_id}/adjustments")
            assert response.status_code == 200

            entries = {row["adjustment_id"]: row for row in response.json()}
            assert entries[str(imported_id)]["user_id"] is None
            assert entries[created["adjustment_id"]]["user_id"] == str(user_id)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
def test_khoai_48_shop_and_product_history_filters_and_sorting():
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
    other_user_id = uuid.uuid4()
    coffee_id = uuid.uuid4()
    tea_id = uuid.uuid4()
    other_prod_id = uuid.uuid4()

    t1 = datetime(2026, 11, 25, 10, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 11, 27, 10, 0, tzinfo=timezone.utc)
    t3 = datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc)

    with Session(engine) as seed:
        seed.add_all(
            [
                Shop(shop_id=shop_id, name="Main Shop"),
                Shop(shop_id=other_shop_id, name="Other Shop"),
            ]
        )
        seed.commit()

        seed.add_all(
            [
                User(
                    user_id=user_id,
                    shop_id=shop_id,
                    full_name="Lý Du Tuấn",
                    email="tuan@khoai.vn",
                    password_hash="hashed",
                ),
                User(
                    user_id=other_user_id,
                    shop_id=other_shop_id,
                    full_name="Other Owner",
                    email="other@khoai.vn",
                    password_hash="hashed",
                ),
            ]
        )
        seed.add_all(
            [
                Product(
                    product_id=coffee_id,
                    shop_id=shop_id,
                    product_name="Robusta Beans",
                    sku="COF-001",
                    product_category="Beverages",
                    unit_price=Decimal("120000.00"),
                ),
                Product(
                    product_id=tea_id,
                    shop_id=shop_id,
                    product_name="Matcha Powder",
                    sku="TEA-002",
                    product_category="Beverages",
                    unit_price=Decimal("180000.00"),
                ),
                Product(
                    product_id=other_prod_id,
                    shop_id=other_shop_id,
                    product_name="Secret Item",
                    sku="SEC-999",
                    product_category="Other",
                    unit_price=Decimal("50000.00"),
                ),
            ]
        )
        seed.add_all(
            [
                InventoryItem(
                    product_id=coffee_id,
                    shop_id=shop_id,
                    stock_quantity=15,
                    updated_at=t3,
                ),
                InventoryItem(
                    product_id=tea_id,
                    shop_id=shop_id,
                    stock_quantity=8,
                    updated_at=t2,
                ),
                InventoryItem(
                    product_id=other_prod_id,
                    shop_id=other_shop_id,
                    stock_quantity=5,
                    updated_at=t1,
                ),
            ]
        )
        seed.commit()

        seed.add_all(
            [
                InventoryAdjustment(
                    product_id=coffee_id,
                    shop_id=shop_id,
                    user_id=user_id,
                    adjustment_type="increase",
                    previous_quantity=10,
                    quantity_change=10,
                    new_quantity=20,
                    reason="Morning supplier delivery",
                    created_at=t1,
                ),
                InventoryAdjustment(
                    product_id=tea_id,
                    shop_id=shop_id,
                    user_id=user_id,
                    adjustment_type="set",
                    previous_quantity=0,
                    quantity_change=8,
                    new_quantity=8,
                    reason="Initial stock count",
                    created_at=t2,
                ),
                InventoryAdjustment(
                    product_id=coffee_id,
                    shop_id=shop_id,
                    user_id=user_id,
                    adjustment_type="decrease",
                    previous_quantity=20,
                    quantity_change=-5,
                    new_quantity=15,
                    reason="Damaged bags discarded",
                    created_at=t3,
                ),
                InventoryAdjustment(
                    product_id=other_prod_id,
                    shop_id=other_shop_id,
                    user_id=other_user_id,
                    adjustment_type="increase",
                    previous_quantity=0,
                    quantity_change=5,
                    new_quantity=5,
                    reason="Other shop entry",
                    created_at=t3,
                ),
            ]
        )
        seed.commit()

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
            # 1. All shop transactions sorted DESC by default, enriched with product & user info
            all_res = client.get("/api/v1/inventory/adjustments")
            assert all_res.status_code == 200
            rows = all_res.json()
            assert len(rows) == 3
            assert [r["reason"] for r in rows] == [
                "Damaged bags discarded",
                "Initial stock count",
                "Morning supplier delivery",
            ]
            assert rows[0]["product_name"] == "Robusta Beans"
            assert rows[0]["sku"] == "COF-001"
            assert rows[0]["user_name"] == "Lý Du Tuấn"

            # 2. Ascending sort order
            asc_res = client.get("/api/v1/inventory/adjustments?sort_order=asc")
            assert asc_res.status_code == 200
            assert asc_res.json()[0]["reason"] == "Morning supplier delivery"

            # 3. Search by product name, SKU, or reason (case-insensitive)
            by_sku = client.get("/api/v1/inventory/adjustments?search=tea-002")
            assert by_sku.status_code == 200
            assert len(by_sku.json()) == 1
            assert by_sku.json()[0]["product_name"] == "Matcha Powder"

            by_reason = client.get("/api/v1/inventory/adjustments?search=SUPPLIER")
            assert by_reason.status_code == 200
            assert len(by_reason.json()) == 1
            assert by_reason.json()[0]["adjustment_type"] == "increase"

            # 4. Filter by adjustment_type and date range
            filtered = client.get(
                "/api/v1/inventory/adjustments",
                params={
                    "start_date": "2026-11-26T00:00:00Z",
                    "end_date": "2026-11-28T23:59:59Z",
                },
            )
            assert filtered.status_code == 200
            assert len(filtered.json()) == 1
            assert filtered.json()[0]["sku"] == "TEA-002"

            # 5. Invalid date range returns 400
            bad_range = client.get(
                "/api/v1/inventory/adjustments",
                params={
                    "start_date": "2026-11-30T00:00:00Z",
                    "end_date": "2026-11-20T00:00:00Z",
                },
            )
            assert bad_range.status_code == 400

            # 6. Product-specific history with filter & 404 on unknown product
            prod_res = client.get(
                f"/api/v1/inventory/{coffee_id}/adjustments?adjustment_type=decrease"
            )
            assert prod_res.status_code == 200
            assert len(prod_res.json()) == 1
            assert prod_res.json()[0]["quantity_change"] == -5

            assert (
                client.get(f"/api/v1/inventory/{uuid.uuid4()}/adjustments").status_code
                == 404
            )
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
def test_khoai_48_review_edge_cases():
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
    user_id = uuid.uuid4()
    product_id = uuid.uuid4()

    shared_ts = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)
    older_ts = datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)

    with Session(engine) as seed:
        seed.add(Shop(shop_id=shop_id, name="Main Shop"))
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
        seed.add(
            Product(
                product_id=product_id,
                shop_id=shop_id,
                product_name="Arabica Reserve",
                sku="ARA-100",
                product_category="Coffee",
                unit_price=Decimal("150000.00"),
            )
        )
        seed.add(
            InventoryItem(
                product_id=product_id,
                shop_id=shop_id,
                stock_quantity=30,
                updated_at=shared_ts,
            )
        )
        seed.commit()

        seed.add_all(
            [
                # 1. Deleted user (user_id=None) + literal '%' and '_' in reason
                InventoryAdjustment(
                    product_id=product_id,
                    shop_id=shop_id,
                    user_id=None,
                    adjustment_type="increase",
                    previous_quantity=0,
                    quantity_change=10,
                    new_quantity=10,
                    reason="50% promo_pack intake",
                    created_at=older_ts,
                ),
                # 2 & 3. Two records sharing the exact same created_at timestamp
                InventoryAdjustment(
                    product_id=product_id,
                    shop_id=shop_id,
                    user_id=user_id,
                    adjustment_type="increase",
                    previous_quantity=10,
                    quantity_change=10,
                    new_quantity=20,
                    reason="Batch A arrival",
                    created_at=shared_ts,
                ),
                InventoryAdjustment(
                    product_id=product_id,
                    shop_id=shop_id,
                    user_id=user_id,
                    adjustment_type="increase",
                    previous_quantity=20,
                    quantity_change=10,
                    new_quantity=30,
                    reason="Batch B arrival",
                    created_at=shared_ts,
                ),
            ]
        )
        seed.commit()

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
            # 1. Record with user_id=NULL does not 500 on shop-wide or product-specific routes
            all_res = client.get("/api/v1/inventory/adjustments")
            assert all_res.status_code == 200
            all_rows = all_res.json()
            assert len(all_rows) == 3
            null_user_rows = [r for r in all_rows if r["user_id"] is None]
            assert len(null_user_rows) == 1
            assert null_user_rows[0]["user_name"] is None

            prod_res = client.get(f"/api/v1/inventory/{product_id}/adjustments")
            assert prod_res.status_code == 200
            assert len(prod_res.json()) == 3

            # 2. Mixed naive start_date + timezone-aware end_date normalizes cleanly
            mixed_ok = client.get(
                "/api/v1/inventory/adjustments",
                params={
                    "start_date": "2026-11-26",
                    "end_date": "2026-11-27T23:59:59Z",
                },
            )
            assert mixed_ok.status_code == 200
            assert len(mixed_ok.json()) == 2

            mixed_invalid = client.get(
                "/api/v1/inventory/adjustments",
                params={
                    "start_date": "2026-11-28",
                    "end_date": "2026-11-27T23:59:59Z",
                },
            )
            assert mixed_invalid.status_code == 400

            # 3. Consecutive pages across identical created_at timestamps do not skip or duplicate
            page_1 = client.get(
                "/api/v1/inventory/adjustments",
                params={"limit": 1, "offset": 0},
            )
            page_2 = client.get(
                "/api/v1/inventory/adjustments",
                params={"limit": 1, "offset": 1},
            )
            assert page_1.status_code == 200
            assert page_2.status_code == 200
            first_item = page_1.json()[0]
            second_item = page_2.json()[0]
            assert first_item["created_at"] == second_item["created_at"]
            assert first_item["adjustment_id"] != second_item["adjustment_id"]
            assert {first_item["reason"], second_item["reason"]} == {
                "Batch A arrival",
                "Batch B arrival",
            }

            # 4. '%' and '_' in search match literally instead of acting as SQL LIKE wildcards
            pct_res = client.get("/api/v1/inventory/adjustments", params={"search": "%"})
            assert pct_res.status_code == 200
            assert len(pct_res.json()) == 1
            assert pct_res.json()[0]["reason"] == "50% promo_pack intake"

            underscore_res = client.get(
                "/api/v1/inventory/adjustments", params={"search": "_"}
            )
            assert underscore_res.status_code == 200
            assert len(underscore_res.json()) == 1
            assert underscore_res.json()[0]["reason"] == "50% promo_pack intake"
    finally:
        app.dependency_overrides.clear()
<<<<<<< HEAD
        engine.dispose()
=======
        engine.dispose()
>>>>>>> 7c27b87758845a8d20216bd6352871cbca74b798
