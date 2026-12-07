from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def test_record_sale_requires_authentication():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/sales",
            json={
                "items": [
                    {
                        "product_id": str(uuid4()),
                        "quantity": 1,
                        "selling_price": "12500.00",
                    }
                ]
            },
        )

    assert response.status_code == 401
