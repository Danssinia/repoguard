from collections.abc import Iterator

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db import engine, get_session
from app.main import app
from app.models import Repository


@pytest.fixture(autouse=True)
def isolated_database() -> Iterator[None]:
    """Give each test an empty table, then undo all its database changes."""
    with engine.connect() as connection:
        transaction = connection.begin()
        # The endpoint's commit() only ends a savepoint, so we can still roll back.
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            session.execute(delete(Repository))
            app.dependency_overrides[get_session] = lambda: session
            try:
                yield
            finally:
                app.dependency_overrides.pop(get_session)
        transaction.rollback()
