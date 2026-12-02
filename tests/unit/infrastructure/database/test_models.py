"""Tests for database ORM models."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from nova.infrastructure.database.models import Conversation, Message
from nova.infrastructure.database.types import MessageRole


def test_conversation_can_have_multiple_messages(
    database_session: Session,
) -> None:
    conversation = Conversation(title="Test conversation")

    conversation.messages = [
        Message(role=MessageRole.USER, content="Hello"),
        Message(role=MessageRole.ASSISTANT, content="Hello!"),
    ]

    database_session.add(conversation)
    database_session.flush()

    assert len(conversation.messages) == 2
    assert conversation.messages[0].conversation is conversation
    assert conversation.messages[1].conversation is conversation


def test_message_persists_role_content_and_metadata(
    database_session: Session,
) -> None:
    conversation = Conversation(title="Persistence test")
    message = Message(
        role=MessageRole.USER,
        content="Test message",
        message_metadata={"source": "voice", "language": "fa"},
    )
    conversation.messages.append(message)

    database_session.add(conversation)
    database_session.flush()

    stored_message = database_session.get(Message, message.id)

    assert stored_message is not None
    assert stored_message.role is MessageRole.USER
    assert stored_message.content == "Test message"
    assert stored_message.message_metadata == {
        "source": "voice",
        "language": "fa",
    }
    assert stored_message.conversation_id == conversation.id


def test_deleting_conversation_deletes_its_messages(
    database_session: Session,
) -> None:
    conversation = Conversation(title="Cascade test")
    message = Message(
        role=MessageRole.USER,
        content="This message should be deleted",
    )
    conversation.messages.append(message)

    database_session.add(conversation)
    database_session.flush()

    message_id = message.id

    database_session.delete(conversation)
    database_session.flush()

    assert database_session.get(Message, message_id) is None


def test_messages_are_queryable_by_conversation(
    database_session: Session,
) -> None:
    conversation = Conversation(title="Query test")
    conversation.messages = [
        Message(role=MessageRole.USER, content="First"),
        Message(role=MessageRole.ASSISTANT, content="Second"),
    ]

    database_session.add(conversation)
    database_session.flush()

    statement = select(Message).where(
        Message.conversation_id == conversation.id
    )
    messages = list(database_session.scalars(statement).all())

    assert len(messages) == 2
    assert {message.content for message in messages} == {"First", "Second"}
