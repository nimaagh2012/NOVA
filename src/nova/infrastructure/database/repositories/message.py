"""Message-specific repository implementation."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from nova.infrastructure.database.models import Message
from nova.infrastructure.database.repositories.base import BaseRepository


class MessageRepository(BaseRepository[Message]):
    """Provides database operations for messages."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, Message)

    def get_for_conversation(
        self,
        conversation_id: int,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Message]:
        """Retrieve messages belonging to a conversation in chronological order."""
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(self._session.scalars(statement).all())
