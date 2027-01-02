from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import main
from app.main import app
from app.models import Repository
from app.worker import scan_repository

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
    data = response.json()
    assert data["owner"] == "fastapi"
    assert data["name"] == "fastapi"
    assert isinstance(data["id"], int)


def test_add_repository_rejects_bad_url():
    response = client.post("/api/v1/repositories", json={"url": "https://evil.com/a/b"})
    assert response.status_code == 422


def test_add_same_repository_twice_saves_one_row(session: Session) -> None:
    body = {"url": "https://github.com/fastapi/fastapi"}

    first = client.post("/api/v1/repositories", json=body)
    second = client.post("/api/v1/repositories", json=body)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["owner"] == "fastapi"
    assert count_repositories(session) == 1


def test_bad_url_saves_nothing(session: Session) -> None:
    response = client.post("/api/v1/repositories", json={"url": "https://evil.com/a/b"})

    assert response.status_code == 422
    assert count_repositories(session) == 0


class FakeTask:
    def __init__(self):
        self.sent = []

    def delay(self, scan_id):
        self.sent.append(scan_id)


def test_create_scan_queues_a_job(monkeypatch):
    fake = FakeTask()
    monkeypatch.setattr(main, "scan_repository", fake)

    repo = client.post(
        "/api/v1/repositories", json={"url": "https://github.com/fastapi/fastapi"}
    ).json()
    response = client.post(f"/api/v1/repositories/{repo['id']}/scans")

    assert response.status_code == 202
    body = response.json()
    assert body["status"] == "pending"
    assert fake.sent == [body["id"]]


def test_create_scan_for_unknown_repo_returns_404(monkeypatch):
    fake = FakeTask()
    monkeypatch.setattr(main, "scan_repository", fake)

    response = client.post("/api/v1/repositories/999999/scans")

    assert response.status_code == 404
    assert fake.sent == []


def test_get_scan_returns_pending_scan(monkeypatch):
    monkeypatch.setattr(main, "scan_repository", FakeTask())
    repo = client.post(
        "/api/v1/repositories", json={"url": "https://github.com/fastapi/fastapi"}
    ).json()
    scan = client.post(f"/api/v1/repositories/{repo['id']}/scans").json()

    response = client.get(f"/api/v1/scans/{scan['id']}")

    assert response.status_code == 200
    assert response.json()["status"] == "pending"
    assert response.json()["started_at"] is None


def test_get_unknown_scan_returns_404():
    response = client.get("/api/v1/scans/999999")
    assert response.status_code == 404


def test_scan_task_marks_scan_succeeded(monkeypatch):
    monkeypatch.setattr(main, "scan_repository", FakeTask())
    repo = client.post(
        "/api/v1/repositories", json={"url": "https://github.com/fastapi/fastapi"}
    ).json()
    scan = client.post(f"/api/v1/repositories/{repo['id']}/scans").json()

    scan_repository(scan["id"])

    result = client.get(f"/api/v1/scans/{scan['id']}").json()
    assert result["status"] == "succeeded"
    assert result["started_at"] is not None
    assert result["finished_at"] is not None
