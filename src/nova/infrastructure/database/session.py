from collections.abc import Iterator
from contextlib import contextmanager
from functools import cached_property

from sqlalchemy.orm import Session, sessionmaker

from nova.infrastructure.database.engine import DatabaseEngine


class DatabaseSessionManager:
    """Creates and manages SQLAlchemy database sessions."""

    def __init__(self, database: DatabaseEngine) -> None:
        self._database = database

    @cached_property
    def session_factory(self) -> sessionmaker[Session]:
        return sessionmaker(
            bind=self._database.engine,
            class_=Session,
            autoflush=False,
            expire_on_commit=False,
        )

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Provide a session and guarantee its closure."""
        with self.session_factory() as session:
            yield session
