import pytest

from nova.security.audit.logger import SecurityAuditLogger
from nova.security.audit.models import SecurityAuditEvent
from nova.security.permissions.models import (
    PermissionAction,
    PermissionDecision,
    PermissionResource,
)


@pytest.fixture
def sample_event() -> SecurityAuditEvent:
    return SecurityAuditEvent(
        event_type="permission_check",
        requested_by="file_service",
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        decision=PermissionDecision.ALLOW,
    )


def test_log_stores_event(sample_event: SecurityAuditEvent) -> None:
    logger = SecurityAuditLogger()

    logger.log(sample_event)

    assert logger.get_events() == [sample_event]


def test_get_events_returns_snapshot(
    sample_event: SecurityAuditEvent,
) -> None:
    logger = SecurityAuditLogger()
    logger.log(sample_event)

    events = logger.get_events()
    events.clear()

    assert logger.get_events() == [sample_event]


def test_filter_events_by_type(
    sample_event: SecurityAuditEvent,
) -> None:
    logger = SecurityAuditLogger()
    logger.log(sample_event)

    other_event = SecurityAuditEvent(
        event_type="network_access",
        requested_by="network_service",
        resource=PermissionResource.NETWORK,
        action=PermissionAction.ACCESS,
        decision=PermissionDecision.DENY,
    )
    logger.log(other_event)

    assert logger.get_events_by_type("permission_check") == [sample_event]
    assert logger.get_events_by_type("network_access") == [other_event]
    assert logger.get_events_by_type("unknown") == []


def test_clear_removes_all_events(
    sample_event: SecurityAuditEvent,
) -> None:
    logger = SecurityAuditLogger()
    logger.log(sample_event)

    assert logger.clear() == 1
    assert logger.get_events() == []


def test_clear_returns_zero_when_empty() -> None:
    logger = SecurityAuditLogger()

    assert logger.clear() == 0


def test_max_events_limits_storage(
    sample_event: SecurityAuditEvent,
) -> None:
    logger = SecurityAuditLogger(max_events=2)

    events = [
        sample_event,
        sample_event.model_copy(update={"event_type": "event_2"}),
        sample_event.model_copy(update={"event_type": "event_3"}),
    ]

    for event in events:
        logger.log(event)

    assert logger.get_events() == events[1:]


def test_max_events_must_be_positive() -> None:
    with pytest.raises(ValueError):
        SecurityAuditLogger(max_events=0)

    with pytest.raises(ValueError):
        SecurityAuditLogger(max_events=-1)
