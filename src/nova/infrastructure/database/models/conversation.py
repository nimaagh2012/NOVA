"""Conversation model for NOVA."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nova.infrastructure.database.base import (
    Base,
    PrimaryKeyMixin,
    TimestampMixin,
)

if TYPE_CHECKING:
    from nova.infrastructure.database.models.message import Message


class Conversation(PrimaryKeyMixin, TimestampMixin, Base):
    """Represents a conversation session managed by NOVA."""

    __tablename__ = "conversations"

    title: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    language: Mapped[str] = mapped_column(
        String(5),
        nullable=False,
        default="fa",
    )

    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
    )
