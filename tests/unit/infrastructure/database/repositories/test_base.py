"""Tests for the generic base repository."""

from sqlalchemy.orm import Session

from nova.infrastructure.database.models import Conversation
from nova.infrastructure.database.repositories.base import BaseRepository


def test_get_by_id_returns_none_for_missing_entity(
    database_session: Session,
) -> None:
    repository = BaseRepository(database_session, Conversation)

    assert repository.get_by_id(999) is None


def test_get_all_returns_all_entities(database_session: Session) -> None:
    repository = BaseRepository(database_session, Conversation)

    first = Conversation(title="First", language="en")
    second = Conversation(title="Second", language="fa")

    repository.add(first)
    repository.add(second)
    repository.flush()

    results = repository.get_all()

    assert len(results) == 2
    assert {item.title for item in results} == {"First", "Second"}


def test_get_all_supports_pagination(database_session: Session) -> None:
    repository = BaseRepository(database_session, Conversation)

    for index in range(3):
        repository.add(
            Conversation(title=f"Conversation {index}", language="en")
        )

    repository.flush()

    results = repository.get_all(limit=1, offset=1)

    assert len(results) == 1


def test_add_returns_same_entity(database_session: Session) -> None:
    repository = BaseRepository(database_session, Conversation)
    conversation = Conversation(title="Test", language="en")

    result = repository.add(conversation)

    assert result is conversation


def test_delete_marks_entity_for_deletion(
    database_session: Session,
) -> None:
    repository = BaseRepository(database_session, Conversation)
    conversation = Conversation(title="Delete", language="en")

    repository.add(conversation)
    repository.flush()

    repository.delete(conversation)
    repository.flush()

    assert repository.get_by_id(conversation.id) is None
