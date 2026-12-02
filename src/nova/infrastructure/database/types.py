"""Shared database types and enumerations."""

from enum import StrEnum


class MessageRole(StrEnum):
    """Supported roles for conversation messages."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"
