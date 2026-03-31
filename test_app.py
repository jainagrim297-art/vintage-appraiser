import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Vintage Appraiser API is running!"}

def test_read_brands_empty():
    # Will be empty initially if database hasn't been populated
    response = client.get("/api/brands/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_read_brand_not_found():
    response = client.get("/api/brands/99999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Brand not found"}
