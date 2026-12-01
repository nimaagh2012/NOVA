from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from nova.security.permissions.models import (
    PermissionAction,
    PermissionDecision,
    PermissionResource,
)


class SecurityAuditEvent(BaseModel):
    """Structured record of a security-related event."""

    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    event_type: str = Field(min_length=1, max_length=100)
    requested_by: str = Field(min_length=1, max_length=100)

    resource: PermissionResource
    action: PermissionAction
    decision: PermissionDecision

    reason: str = Field(default="", max_length=500)
