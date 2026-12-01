from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PermissionResource(StrEnum):
    FILE_SYSTEM = "file_system"
    MICROPHONE = "microphone"
    CAMERA = "camera"
    NETWORK = "network"
    APPLICATIONS = "applications"
    SYSTEM = "system"
    MEMORY = "memory"
    MODEL_RUNTIME = "model_runtime"


class PermissionAction(StrEnum):
    READ = "read"
    WRITE = "write"
    CREATE = "create"
    DELETE = "delete"
    EXECUTE = "execute"
    ACCESS = "access"
    MODIFY_SETTINGS = "modify_settings"


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PermissionDecision(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class PermissionScope(StrEnum):
    SESSION = "session"
    TEMPORARY = "temporary"
    PERMANENT = "permanent"


class Permission(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    resource: PermissionResource
    action: PermissionAction
    granted_to: str = Field(min_length=1, max_length=100)
    scope: PermissionScope = PermissionScope.SESSION
    risk_level: RiskLevel = RiskLevel.MEDIUM
    granted_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
    expires_at: datetime | None = None
    description: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def validate_expiration(self) -> "Permission":
        if self.scope == PermissionScope.TEMPORARY and self.expires_at is None:
            raise ValueError("Temporary permissions must have an expiration.")

        if self.scope != PermissionScope.TEMPORARY and self.expires_at is not None:
            raise ValueError(
                "Only temporary permissions may have an expiration."
            )

        if self.expires_at is not None and self.expires_at <= self.granted_at:
            raise ValueError("Expiration must be later than grant time.")

        return self

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False

        return datetime.now(UTC) >= self.expires_at


class PermissionRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    resource: PermissionResource
    action: PermissionAction
    requested_by: str = Field(min_length=1, max_length=100)
    reason: str = Field(default="", max_length=1000)
    risk_level: RiskLevel = RiskLevel.MEDIUM


class PermissionResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    decision: PermissionDecision
    request: PermissionRequest
    reason: str = Field(min_length=1, max_length=1000)
    evaluated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )