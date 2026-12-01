import pytest

from nova.security.audit.logger import SecurityAuditLogger
from nova.security.permissions.manager import PermissionManager
from nova.security.permissions.models import (
    Permission,
    PermissionAction,
    PermissionDecision,
    PermissionRequest,
    PermissionResource,
    RiskLevel,
)
from nova.security.policies.engine import PermissionPolicyEngine


@pytest.fixture
def permission_manager() -> PermissionManager:
    return PermissionManager()


@pytest.fixture
def policy_engine(
    permission_manager: PermissionManager,
) -> PermissionPolicyEngine:
    return PermissionPolicyEngine(permission_manager)


def test_allows_authorized_low_risk_request(
    permission_manager: PermissionManager,
    policy_engine: PermissionPolicyEngine,
) -> None:
    permission_manager.grant(
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.READ,
            granted_to="file_service",
        )
    )

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        requested_by="file_service",
        risk_level=RiskLevel.LOW,
    )

    assert policy_engine.evaluate(request) == PermissionDecision.ALLOW


def test_denies_request_without_permission(
    policy_engine: PermissionPolicyEngine,
) -> None:
    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        requested_by="file_service",
        risk_level=RiskLevel.LOW,
    )

    assert policy_engine.evaluate(request) == PermissionDecision.DENY


def test_denies_request_when_permission_belongs_to_another_service(
    permission_manager: PermissionManager,
    policy_engine: PermissionPolicyEngine,
) -> None:
    permission_manager.grant(
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.READ,
            granted_to="network_service",
        )
    )

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        requested_by="file_service",
        risk_level=RiskLevel.LOW,
    )

    assert policy_engine.evaluate(request) == PermissionDecision.DENY


@pytest.mark.parametrize(
    "risk_level",
    [RiskLevel.HIGH, RiskLevel.CRITICAL],
)
def test_requires_approval_for_high_risk_operations(
    policy_engine: PermissionPolicyEngine,
    risk_level: RiskLevel,
) -> None:
    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.DELETE,
        requested_by="file_service",
        risk_level=risk_level,
    )

    assert (
        policy_engine.evaluate(request)
        == PermissionDecision.REQUIRE_APPROVAL
    )


def test_medium_risk_request_requires_permission(
    permission_manager: PermissionManager,
    policy_engine: PermissionPolicyEngine,
) -> None:
    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.WRITE,
        requested_by="file_service",
        risk_level=RiskLevel.MEDIUM,
    )

    assert policy_engine.evaluate(request) == PermissionDecision.DENY

    permission_manager.grant(
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.WRITE,
            granted_to="file_service",
        )
    )

    assert policy_engine.evaluate(request) == PermissionDecision.ALLOW


def test_high_risk_request_requires_approval_even_with_permission(
    permission_manager: PermissionManager,
    policy_engine: PermissionPolicyEngine,
) -> None:
    permission_manager.grant(
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.DELETE,
            granted_to="file_service",
        )
    )

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.DELETE,
        requested_by="file_service",
        risk_level=RiskLevel.HIGH,
    )

    assert (
        policy_engine.evaluate(request)
        == PermissionDecision.REQUIRE_APPROVAL
    )


def test_policy_engine_records_allowed_decision(
    permission_manager: PermissionManager,
) -> None:
    audit_logger = SecurityAuditLogger()
    engine = PermissionPolicyEngine(permission_manager, audit_logger)

    permission_manager.grant(
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.READ,
            granted_to="file_service",
        )
    )

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        requested_by="file_service",
        risk_level=RiskLevel.LOW,
    )

    decision = engine.evaluate(request)

    assert decision == PermissionDecision.ALLOW

    events = audit_logger.get_events()
    assert len(events) == 1
    assert events[0].decision == PermissionDecision.ALLOW
    assert events[0].event_type == "permission_evaluation"
    assert events[0].requested_by == "file_service"


def test_policy_engine_records_denied_decision() -> None:
    audit_logger = SecurityAuditLogger()
    engine = PermissionPolicyEngine(PermissionManager(), audit_logger)

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.DELETE,
        requested_by="file_service",
        risk_level=RiskLevel.LOW,
    )

    decision = engine.evaluate(request)

    assert decision == PermissionDecision.DENY

    events = audit_logger.get_events()
    assert len(events) == 1
    assert events[0].decision == PermissionDecision.DENY
    assert events[0].requested_by == "file_service"


def test_policy_engine_records_approval_requirement() -> None:
    audit_logger = SecurityAuditLogger()
    engine = PermissionPolicyEngine(PermissionManager(), audit_logger)

    request = PermissionRequest(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.DELETE,
        requested_by="file_service",
        risk_level=RiskLevel.CRITICAL,
    )

    decision = engine.evaluate(request)

    assert decision == PermissionDecision.REQUIRE_APPROVAL

    events = audit_logger.get_events()
    assert len(events) == 1
    assert events[0].decision == PermissionDecision.REQUIRE_APPROVAL
    assert events[0].requested_by == "file_service"