from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db import get_session
from app.github_url import parse_github_url
from app.models import Repository, Scan, ScanStatus
from app.worker import scan_repository

app = FastAPI(title="RepoGuard")


class RepositoryIn(BaseModel):
    url: str


class RepositoryOut(BaseModel):
    id: int
    owner: str
    name: str


class ScanOut(BaseModel):
    id: int
    repository_id: int
    status: ScanStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error: str | None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/repositories", status_code=201)
def add_repository(
    body: RepositoryIn,
    response: Response,
    session: Annotated[Session, Depends(get_session)],
) -> RepositoryOut:
    try:
        owner, name = parse_github_url(body.url)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    statement = (
        insert(Repository)
        .values(owner=owner, name=name)
        .on_conflict_do_nothing(index_elements=["owner", "name"])
        .returning(Repository)
    )
    repository = session.scalars(statement).first()
    if repository is None:
        existing = select(Repository).where(
            Repository.owner == owner, Repository.name == name
        )
        repository = session.scalars(existing).one()
        response.status_code = 200

    session.commit()
    return RepositoryOut(id=repository.id, owner=repository.owner, name=repository.name)


@app.post("/api/v1/repositories/{repository_id}/scans", status_code=202)
def create_scan(
    repository_id: int,
    session: Annotated[Session, Depends(get_session)],
) -> ScanOut:
    repository = session.get(Repository, repository_id)
    if repository is None:
        raise HTTPException(status_code=404, detail="Repository not found")

    scan = Scan(repository_id=repository.id)
    session.add(scan)
    session.commit()

    scan_repository.delay(scan.id)

    return ScanOut.model_validate(scan, from_attributes=True)


@app.get("/api/v1/scans/{scan_id}")
def get_scan(
    scan_id: int,
    session: Annotated[Session, Depends(get_session)],
) -> ScanOut:
    scan = session.get(Scan, scan_id)
    if scan is None:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanOut.model_validate(scan, from_attributes=True)
