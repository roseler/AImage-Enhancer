"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from PIL import Image
import io


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def test_image():
    """Create a test image."""
    img = Image.new("RGB", (100, 100), color="red")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert "name" in data


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_ready_endpoint(client):
    """Test readiness check endpoint."""
    response = client.get("/ready")
    # May be 200 or 503 depending on model loading
    assert response.status_code in [200, 503]


def test_enhance_endpoint_invalid_file(client):
    """Test enhance endpoint with invalid file."""
    response = client.post(
        "/api/enhance",
        files={"file": ("test.txt", b"not an image", "text/plain")},
        params={"scale": 4}
    )
    assert response.status_code in [400, 422]


def test_enhance_endpoint_missing_file(client):
    """Test enhance endpoint without file."""
    response = client.post("/api/enhance", params={"scale": 4})
    assert response.status_code == 422


def test_enhance_endpoint_invalid_scale(client, test_image):
    """Test enhance endpoint with invalid scale."""
    response = client.post(
        "/api/enhance",
        files={"file": ("test.png", test_image.read(), "image/png")},
        params={"scale": 5}  # Invalid scale
    )
    assert response.status_code == 422

