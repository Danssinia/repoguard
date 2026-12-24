from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "bad"}


def test_add_repository():
    response = client.post(
        "/api/v1/repositories", json={"url": "https://github.com/fastapi/fastapi"}
    )
    assert response.status_code == 201
    assert response.json() == {"owner": "fastapi", "name": "fastapi"}


def test_add_repository_rejects_bad_url():
    response = client.post("/api/v1/repositories", json={"url": "https://evil.com/a/b"})
    assert response.status_code == 422
