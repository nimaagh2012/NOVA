from nova.security.audit.logger import SecurityAuditLogger
from nova.security.audit.models import SecurityAuditEvent
from nova.security.permissions.manager import PermissionManager
from nova.security.permissions.models import (
    PermissionDecision,
    PermissionRequest,
    RiskLevel,
)


class PermissionPolicyEngine:
    """Evaluate permission requests using centralized security policies."""

    _APPROVAL_REQUIRED_LEVELS = {
        RiskLevel.HIGH,
        RiskLevel.CRITICAL,
    }

    def __init__(
        self,
        permission_manager: PermissionManager,
        audit_logger: SecurityAuditLogger | None = None,
    ) -> None:
        self._permission_manager = permission_manager
        self._audit_logger = audit_logger

    def evaluate(self, request: PermissionRequest) -> PermissionDecision:
        """Evaluate a request and record the resulting security decision."""

        if request.risk_level in self._APPROVAL_REQUIRED_LEVELS:
            decision = PermissionDecision.REQUIRE_APPROVAL

        elif not self._permission_manager.has_permission(
            request.resource,
            request.action,
            request.requested_by,
        ):
            decision = PermissionDecision.DENY

        else:
            decision = PermissionDecision.ALLOW

        if self._audit_logger is not None:
            event = SecurityAuditEvent(
                event_type="permission_evaluation",
                requested_by=request.requested_by,
                resource=request.resource,
                action=request.action,
                decision=decision,
            )
            self._audit_logger.log(event)

        return decision
