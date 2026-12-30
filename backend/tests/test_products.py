from fastapi.testclient import TestClient
from datetime import datetime, timedelta, timezone
from uuid import uuid4, UUID
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from decimal import Decimal

from pydantic import ValidationError
from pytest import mark, raises
from starlette import responses

from app.schema import CreateProductRequest

from pytest import MonkeyPatch, fixture

from app.main import app
from app.sessions import AccessSession, require_active_session
from app.db import Base, get_db
from app.models import InventoryItem, Product, Shop, DemandForecast

def test_list_products_requires_a_session():
    with TestClient(app) as client:
        response = client.get("/api/v1/products")

    assert response.status_code == 401

@fixture
def signed_in_products(tmp_path, monkeypatch: MonkeyPatch):
    session = AccessSession(
        sub=uuid4(),
        shop_id=uuid4(),
        email="owner@khoai.vn",
        jti=uuid4(),
        exp=datetime.now(timezone.utc) + timedelta(hours=1),
    )
    monkeypatch.setitem(
        app.dependency_overrides,
        require_active_session,
        lambda: session,
    )

    engine = create_engine(f"sqlite:///{tmp_path / 'products.db'}")
    try:
        tables = [
            Base.metadata.tables["stock_alerts"],
            Base.metadata.tables[Shop.__tablename__],
            Base.metadata.tables[Product.__tablename__],
            Base.metadata.tables[InventoryItem.__tablename__],
            Base.metadata.tables[DemandForecast.__tablename__],
        ]
        Base.metadata.create_all(engine, tables=tables)

        def get_test_db():
            with Session(engine) as db_session:
                yield db_session

        monkeypatch.setitem(
            app.dependency_overrides,
            get_db,
            get_test_db
        )

        with TestClient(app) as client:
            yield client, engine, session.shop_id
    finally:
        engine.dispose()

def test_list_products_returns_empty_list_for_new_shop(signed_in_products):
    client, _, _ = signed_in_products

    response = client.get("/api/v1/products")

    assert response.status_code == 200
    assert response.json() == []

@fixture
def products_in_two_shops(signed_in_products):
    client, engine, shop_id = signed_in_products
    other_shop_id = uuid4()
    own_product_id = uuid4()
    other_product_id = uuid4()

    with Session(engine) as db:
        db.add_all([
            Shop(shop_id=shop_id, name="Shop A"),
            Shop(shop_id=other_shop_id, name="Shop B"),
        ])
        db.flush()  # Insert the shops before their products.
        db.add_all([
            Product(
                product_id=own_product_id,
                shop_id=shop_id,
                product_name="Product A",
                sku="SKU-A",
                product_category="Groceries",
                unit_price=Decimal("9.99"),
                description="Original description",
            ),
            Product(
                product_id=other_product_id,
                shop_id=other_shop_id,
                product_name="Product B",
                sku="SKU-B",
                product_category="Groceries",
                unit_price=Decimal("9.99"),
            ),
        ])
        db.commit()

    own_product = {
        "product_id": str(own_product_id),
        "product_name": "Product A",
        "sku": "SKU-A",
        "product_category": "Groceries",
        "description": "Original description",
        "unit_price": "9.99",
        "status": "ACTIVE",
        "reorder_threshold": None,
    }
    return client, own_product, other_product_id


def test_list_products_only_returns_products_for_signed_in_shop(products_in_two_shops):
    client, own_product, _ = products_in_two_shops

    response = client.get("/api/v1/products")

    assert response.status_code == 200
    assert response.json() == [own_product]


def test_list_products_can_include_inactive_products_from_signed_in_shop(
    products_in_two_shops,
):
    client, own_product, _ = products_in_two_shops
    product_id = own_product["product_id"]

    assert client.delete(f"/api/v1/products/{product_id}").status_code == 204
    assert client.get("/api/v1/products").json() == []

    response = client.get("/api/v1/products", params={"include_inactive": True})

    assert response.status_code == 200
    assert [(item["product_id"], item["status"]) for item in response.json()] == [
        (product_id, "INACTIVE")
    ]


def test_get_product_only_returns_products_for_signed_in_shop(products_in_two_shops):
    client, own_product, other_product_id = products_in_two_shops

    response = client.get(f"/api/v1/products/{own_product['product_id']}")

    assert response.status_code == 200
    assert response.json() == {**own_product, "image_url": None}
    assert client.get(f"/api/v1/products/{other_product_id}").status_code == 404
    assert client.get(f"/api/v1/products/{uuid4()}").status_code == 404

def test_create_product_request_sku_and_price():
    product = CreateProductRequest(
        product_name="Grammy Awards",
        sku="GRAMMY-2024",
        product_category="Music",
        unit_price=Decimal("19.99"),
    )
    assert product.product_name == "Grammy Awards"
    assert product.sku == "GRAMMY-2024"
    assert product.product_category == "Music"
    assert product.unit_price == Decimal("19.99")
    assert product.description is None

@mark.parametrize(
    ("field", "value"),
    [
        ("product_name", "  "),
        ("sku", ""),
        ("product_category", "   "),
        ("unit_price", "-0.01"),
        ("unit_price", "1.234"),
    ],
)
def test_create_product_request_invalid_fields(field, value):
    payload = {
        "product_name": "Adele secret album",
        "sku": "BYC-2026",
        "product_category": "Music",
        "unit_price": "66.66",
    }
    payload[field] = value

    with raises(ValidationError) as error:
        CreateProductRequest.model_validate(payload)

    assert error.value.errors()[0]["loc"] == (field,)

def test_create_product_saves_product_for_signed_in_shop(signed_in_products):
    client, engine, shop_id = signed_in_products

    with Session(engine) as db:
        db.add(Shop(shop_id=shop_id, name="Shop A"))
        db.commit()

    response = client.post(
        "/api/v1/products",
        json={
            "product_name": "New Product",
            "sku": "NEW-001",
            "product_category": "Category A",
            "unit_price": "9.99",
        },
    )

    assert response.status_code == 201
    product_id = UUID(response.json()["product_id"])

    with Session(engine) as db:
        saved_product = db.get(Product, product_id)
        assert saved_product is not None
        assert saved_product.shop_id == shop_id
        assert saved_product.product_name == "New Product"
        assert saved_product.sku == "NEW-001"
        assert saved_product.product_category == "Category A"
        assert saved_product.unit_price == Decimal("9.99")
        assert saved_product.description is None

def test_new_product_can_be_adjusted_and_has_inventory_history(tmp_path, monkeypatch):
    database_url = f"sqlite:///{tmp_path / 'product-inventory.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET_KEY", "a" * 64)
    engine = create_engine(database_url)
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()

    origin = "https://khoai.test"
    credentials = {"email": "owner@khoai.vn", "password": "Password123"}
    with TestClient(app, base_url=origin, headers={"Origin": origin}) as client:
        registered = client.post(
            "/api/v1/auth/register",
            json={
                **credentials,
                "full_name": "Shop Owner",
                "shop_name": "Shop A",
                "confirm_password": credentials["password"],
            },
        )
        assert registered.status_code == 201
        assert client.post("/api/v1/auth/login", json=credentials).status_code == 200

        created = client.post(
            "/api/v1/products",
            json={
                "product_name": "Tea",
                "sku": "TEA-001",
                "product_category": "Groceries",
                "unit_price": "9.99",
            },
        )
        assert created.status_code == 201
        inventory_url = f"/api/v1/inventory/{created.json()['product_id']}"
        history_url = f"{inventory_url}/adjustments"

        inventory = client.get(inventory_url)
        assert inventory.status_code == 200
        assert inventory.json()["stock_quantity"] == 0
        assert inventory.json()["shop_id"] == registered.json()["shop_id"]

        empty_history = client.get(history_url)
        assert empty_history.status_code == 200
        assert empty_history.json() == []

        adjustment = client.post(
            history_url,
            json={"adjustment_type": "increase", "quantity": 5, "reason": "Delivery"},
        )
        assert adjustment.status_code == 201
        assert adjustment.json()["new_quantity"] == 5
        assert client.get(inventory_url).json()["stock_quantity"] == 5

        history = client.get(history_url)
        assert history.status_code == 200
        assert history.json() == [adjustment.json()]


def test_update_product_changes_only_supplied_fields(products_in_two_shops):
    client, own_product, _ = products_in_two_shops
    url = f"/api/v1/products/{own_product['product_id']}"

    response = client.patch(url, json={"product_name": "Updated Product"})

    assert response.status_code == 200

    saved = client.get(url)
    assert saved.status_code == 200
    assert saved.json() == {
        **own_product,
        "image_url": None,
        "product_name": "Updated Product",
    }

def test_update_product_rejects_another_shops_product(products_in_two_shops):
    client, _, other_product_id = products_in_two_shops

    response = client.patch(
        f"/api/v1/products/{other_product_id}",
        json={"product_name": "Updated Product"},
    )

    assert response.status_code == 404


@mark.parametrize(
    ("payload", "expected_description"),
    [
        ({"product_name": "Renamed Product"}, "Original description"),
        ({"description": None}, None),
    ],
    ids=["omitted-description", "explicit-null"],
)
def test_update_product_description(
    products_in_two_shops,
    signed_in_products,
    payload,
    expected_description,
):
    client, own_product, _ = products_in_two_shops
    _, engine, _ = signed_in_products
    product_id = UUID(own_product["product_id"])

    response = client.patch(f"/api/v1/products/{product_id}", json=payload)

    assert response.status_code == 200
    with Session(engine) as db:
        saved = db.get(Product, product_id)
        assert saved is not None
        assert saved.description == expected_description

def test_deactivate_product_hides_it_from_the_list(
    products_in_two_shops,
    signed_in_products,
):
    client, own_product, _ = products_in_two_shops
    _, engine, _ = signed_in_products
    product_id = UUID(own_product["product_id"])

    before = client.get("/api/v1/products")
    assert before.status_code == 200
    assert before.json() == [own_product]

    response = client.delete(f"/api/v1/products/{product_id}")
    assert response.status_code == 204

    after = client.get("/api/v1/products")
    assert after.status_code == 200
    assert after.json() == []

    with Session(engine) as db:
        saved = db.get(Product, product_id)
        assert saved is not None
        assert saved.status == "INACTIVE"

def test_deactivate_product_rejects_another_shops_product(products_in_two_shops):
    client, _, other_product_id = products_in_two_shops

    response = client.delete(f"/api/v1/products/{other_product_id}")

    assert response.status_code == 404

def test_create_product_rejects_duplicate_sku_in_the_same_shop(products_in_two_shops):
        client, own_product, _ = products_in_two_shops

        response = client.post(
            "/api/v1/products",
            json={
                "product_name": "Another Product",
                "sku": own_product["sku"],
                "product_category": "Groceries",
                "unit_price": "9.99",
            },
        )

        assert response.status_code == 409

        catalogue = client.get("/api/v1/products")
        assert catalogue.status_code == 200
        assert catalogue.json() == [own_product]

        inventory = client.get("/api/v1/inventory")
        assert inventory.status_code == 200
        assert inventory.json() == []

def test_update_product_rejects_duplicate_sku_in_the_same_shop(products_in_two_shops):
    client, own_product, _ = products_in_two_shops
    created = client.post(
        "/api/v1/products",
        json={
            "product_name": "Second Product",
            "sku": "SECOND-001",
            "product_category": "Groceries",
            "unit_price": "9.99",
        },
    )
    assert created.status_code == 201
    second_product = created.json()
    url = f"/api/v1/products/{second_product['product_id']}"

    response = client.patch(url, json={"sku": own_product["sku"]})

    assert response.status_code == 409
    saved = client.get(url)
    assert saved.status_code == 200
    assert saved.json() == {**second_product, "image_url": None}

def test_creat_product_allows_sku_used_by_another_shop(products_in_two_shops):
    client, _, _ = products_in_two_shops

    response = client.post(
        "/api/v1/products",
        json={
            "product_name": "Shop A Product",
            "sku": "SKU-B",
            "product_category": "Groceries",
            "unit_price": "9.99",
        },
    )

    assert response.status_code == 201
    assert response.json()["sku"] == "SKU-B"
