from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db import get_session
from app.github_url import parse_github_url
from app.models import Repository

app = FastAPI(title="RepoGuard")


class RepositoryIn(BaseModel):
    url: str


class RepositoryOut(BaseModel):
    owner: str
    name: str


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
    return RepositoryOut(owner=repository.owner, name=repository.name)
