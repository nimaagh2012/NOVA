"""Tests for MessageRepository."""

from datetime import UTC, datetime, timedelta

from nova.infrastructure.database.models import Conversation, Message
from nova.infrastructure.database.repositories import MessageRepository
from nova.infrastructure.database.types import MessageRole


def create_conversation(
    database_session,
    title: str,
) -> Conversation:
    conversation = Conversation(title=title)
    database_session.add(conversation)
    database_session.flush()
    return conversation


def create_message(
    database_session,
    conversation_id: int,
    content: str,
    created_at: datetime,
) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=content,
        created_at=created_at,
    )
    database_session.add(message)
    database_session.flush()
    return message


def test_get_for_conversation_returns_chronological_messages(
    database_session,
) -> None:
    conversation = create_conversation(database_session, "Test")

    base_time = datetime(2026, 1, 1, tzinfo=UTC)

    create_message(
        database_session,
        conversation.id,
        "Third",
        base_time + timedelta(minutes=2),
    )
    create_message(
        database_session,
        conversation.id,
        "First",
        base_time,
    )
    create_message(
        database_session,
        conversation.id,
        "Second",
        base_time + timedelta(minutes=1),
    )

    repository = MessageRepository(database_session)
    messages = repository.get_for_conversation(conversation.id)

    assert [message.content for message in messages] == [
        "First",
        "Second",
        "Third",
    ]


def test_get_for_conversation_supports_pagination(database_session) -> None:
    conversation = create_conversation(database_session, "Pagination")
    base_time = datetime(2026, 1, 1, tzinfo=UTC)

    for index in range(5):
        create_message(
            database_session,
            conversation.id,
            f"Message {index}",
            base_time + timedelta(minutes=index),
        )

    repository = MessageRepository(database_session)
    messages = repository.get_for_conversation(
        conversation.id,
        limit=2,
        offset=1,
    )

    assert [message.content for message in messages] == [
        "Message 1",
        "Message 2",
    ]


def test_get_for_conversation_excludes_other_conversations(
    database_session,
) -> None:
    first_conversation = create_conversation(database_session, "First")
    second_conversation = create_conversation(database_session, "Second")
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    create_message(
        database_session,
        first_conversation.id,
        "First conversation message",
        created_at,
    )
    create_message(
        database_session,
        second_conversation.id,
        "Second conversation message",
        created_at,
    )

    repository = MessageRepository(database_session)
    messages = repository.get_for_conversation(first_conversation.id)

    assert [message.content for message in messages] == [
        "First conversation message",
    ]


def test_get_for_conversation_returns_empty_list_when_no_messages(
    database_session,
) -> None:
    conversation = create_conversation(database_session, "Empty")
    repository = MessageRepository(database_session)

    messages = repository.get_for_conversation(conversation.id)

    assert messages == []
