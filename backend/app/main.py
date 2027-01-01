from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_session
from app.github_url import parse_github_url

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
    session: Annotated[Session, Depends(get_session)],
) -> RepositoryOut:
    try:
        owner, name = parse_github_url(body.url)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return RepositoryOut(owner=owner, name=name)
