from fastapi.testclient import TestClient

from app.main import app


def test_health():
    # Integration test requires MongoDB; run the app with a test database.
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
