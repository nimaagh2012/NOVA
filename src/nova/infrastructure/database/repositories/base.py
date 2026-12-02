"""Generic SQLAlchemy repository implementation."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from nova.infrastructure.database.base import Base


class BaseRepository[ModelT: Base]:
    """Provides common database operations for ORM models."""

    def __init__(self, session: Session, model: type[ModelT]) -> None:
        self._session = session
        self._model = model

    def get_by_id(self, entity_id: int) -> ModelT | None:
        """Retrieve an entity by its primary key."""
        return self._session.get(self._model, entity_id)

    def get_all(self, *, limit: int = 100, offset: int = 0) -> list[ModelT]:
        """Retrieve entities with pagination."""
        statement = select(self._model).offset(offset).limit(limit)
        return list(self._session.scalars(statement).all())

    def add(self, entity: ModelT) -> ModelT:
        """Add an entity to the current session."""
        self._session.add(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        """Mark an entity for deletion."""
        self._session.delete(entity)

    def flush(self) -> None:
        """Flush pending changes without committing the transaction."""
        self._session.flush()
