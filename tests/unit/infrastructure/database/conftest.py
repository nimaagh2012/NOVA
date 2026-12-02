"""Shared fixtures for database tests."""

from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from nova.infrastructure.database.base import Base
from nova.infrastructure.database.engine import DatabaseEngine
from nova.infrastructure.database.models import Conversation  # noqa: F401
from nova.infrastructure.database.session import DatabaseSessionManager


@pytest.fixture
def database_session() -> Iterator[Session]:
    """Provide an isolated in-memory database session."""
    database = DatabaseEngine("sqlite:///:memory:")

    Base.metadata.create_all(database.engine)

    manager = DatabaseSessionManager(database)

    try:
        with manager.session() as session:
            yield session
    finally:
        Base.metadata.drop_all(database.engine)
        database.dispose()
