import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import delete, make_url
from sqlalchemy.orm import Session

ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"

test_url = os.environ.get("TEST_DATABASE_URL")
if not test_url or not (make_url(test_url).database or "").endswith("_test"):
    pytest.exit(
        "TEST_DATABASE_URL must name a database ending in '_test'", returncode=1
    )

# app.db reads DATABASE_URL when it is imported, so this must happen first.
os.environ["DATABASE_URL"] = test_url


@pytest.fixture(scope="session")
def migrated_database() -> None:
    """Create the tables once per test run, using the real migrations."""
    command.upgrade(Config(ALEMBIC_INI), "head")


@pytest.fixture
def session(migrated_database: None) -> Iterator[Session]:
    """A session for checking what the API really saved."""
    from app.db import SessionLocal

    with SessionLocal() as session:
        yield session


@pytest.fixture(autouse=True)
def clean_repositories(session: Session) -> None:
    """Empty the table before every test."""
    from app.models import Repository

    session.execute(delete(Repository))
    session.commit()
