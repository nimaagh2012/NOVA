"""Conversation-specific repository implementation."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from nova.infrastructure.database.models import Conversation
from nova.infrastructure.database.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    """Provides database operations for conversations."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, Conversation)

    def get_active(self, *, limit: int = 100, offset: int = 0) -> list[Conversation]:
        """Retrieve non-archived conversations."""
        statement = (
            select(Conversation)
            .where(Conversation.is_archived.is_(False))
            .order_by(Conversation.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self._session.scalars(statement).all())

    def get_archived(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Conversation]:
        """Retrieve archived conversations."""
        statement = (
            select(Conversation)
            .where(Conversation.is_archived.is_(True))
            .order_by(Conversation.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self._session.scalars(statement).all())

    def archive(self, conversation: Conversation) -> Conversation:
        """Archive a conversation."""
        conversation.is_archived = True
        return conversation

    def unarchive(self, conversation: Conversation) -> Conversation:
        """Restore an archived conversation."""
        conversation.is_archived = False
        return conversation
