"""Tests for the conversation repository."""


from sqlalchemy.orm import Session

from nova.infrastructure.database.models import Conversation
from nova.infrastructure.database.repositories.conversation import (
    ConversationRepository,
)


def create_conversation(
    session: Session,
    *,
    title: str,
    is_archived: bool = False,
) -> Conversation:
    conversation = Conversation(
        title=title,
        language="en",
        is_archived=is_archived,
    )
    session.add(conversation)
    session.flush()
    return conversation


def test_add_and_get_by_id(database_session: Session) -> None:
    repository = ConversationRepository(database_session)

    conversation = Conversation(title="Test conversation", language="en")
    repository.add(conversation)
    repository.flush()

    retrieved = repository.get_by_id(conversation.id)

    assert retrieved is not None
    assert retrieved.title == "Test conversation"
    assert retrieved.language == "en"


def test_get_active_returns_only_active_conversations(
    database_session: Session,
) -> None:
    repository = ConversationRepository(database_session)

    active = create_conversation(database_session, title="Active")
    create_conversation(
        database_session,
        title="Archived",
        is_archived=True,
    )

    results = repository.get_active()

    assert [conversation.id for conversation in results] == [active.id]


def test_get_archived_returns_only_archived_conversations(
    database_session: Session,
) -> None:
    repository = ConversationRepository(database_session)

    archived = create_conversation(
        database_session,
        title="Archived",
        is_archived=True,
    )
    create_conversation(database_session, title="Active")

    results = repository.get_archived()

    assert [conversation.id for conversation in results] == [archived.id]


def test_archive_and_unarchive(database_session: Session) -> None:
    repository = ConversationRepository(database_session)
    conversation = create_conversation(database_session, title="Test")

    repository.archive(conversation)
    assert conversation.is_archived is True

    repository.unarchive(conversation)
    assert conversation.is_archived is False


def test_get_active_supports_pagination(database_session: Session) -> None:
    repository = ConversationRepository(database_session)

    first = create_conversation(database_session, title="First")
    second = create_conversation(database_session, title="Second")
    third = create_conversation(database_session, title="Third")

    results = repository.get_active(limit=1, offset=1)

    assert len(results) == 1
    assert results[0].id in {first.id, second.id, third.id}


def test_delete_removes_conversation(database_session: Session) -> None:
    repository = ConversationRepository(database_session)
    conversation = create_conversation(database_session, title="Delete me")
    conversation_id = conversation.id

    repository.delete(conversation)
    repository.flush()

    assert repository.get_by_id(conversation_id) is None


def test_repository_does_not_commit(database_session: Session) -> None:
    repository = ConversationRepository(database_session)
    conversation = Conversation(title="Uncommitted", language="en")

    repository.add(conversation)
    repository.flush()

    assert database_session.in_transaction()
