from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.main import app
from app.models import Repository

client = TestClient(app)


def count_repositories(session: Session) -> int:
    return session.scalars(select(func.count()).select_from(Repository)).one()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_add_repository():
    response = client.post(
        "/api/v1/repositories", json={"url": "https://github.com/fastapi/fastapi"}
    )
    assert response.status_code == 201
    assert response.json() == {"owner": "fastapi", "name": "fastapi"}


def test_add_repository_rejects_bad_url():
    response = client.post("/api/v1/repositories", json={"url": "https://evil.com/a/b"})
    assert response.status_code == 422


def test_add_same_repository_twice_saves_one_row(session: Session) -> None:
    body = {"url": "https://github.com/fastapi/fastapi"}

    first = client.post("/api/v1/repositories", json=body)
    second = client.post("/api/v1/repositories", json=body)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json() == {"owner": "fastapi", "name": "fastapi"}
    assert count_repositories(session) == 1


def test_bad_url_saves_nothing(session: Session) -> None:
    response = client.post("/api/v1/repositories", json={"url": "https://evil.com/a/b"})

    assert response.status_code == 422
    assert count_repositories(session) == 0
