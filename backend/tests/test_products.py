from fastapi.testclient import TestClient

from app.main import app


def test_list_products_requires_a_session():
    with TestClient(app) as client:
        response = client.get("api/v1/products")
        
    assert response.status_code == 401