
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to IRCTC Railway Booking System"
    }


def test_invalid_route():
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "openapi" in response.json()
