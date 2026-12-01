from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from nova.security.permissions.manager import PermissionManager
from nova.security.permissions.models import (
    Permission,
    PermissionAction,
    PermissionResource,
    PermissionScope,
)


@pytest.fixture
def manager() -> PermissionManager:
    return PermissionManager()


@pytest.fixture
def file_read_permission() -> Permission:
    return Permission(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        granted_to="file_service",
    )


def test_grant_permission(
    manager: PermissionManager,
    file_read_permission: Permission,
) -> None:
    manager.grant(file_read_permission)

    assert manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.READ,
        "file_service",
    )


def test_revoke_permission(
    manager: PermissionManager,
    file_read_permission: Permission,
) -> None:
    manager.grant(file_read_permission)

    assert manager.revoke(file_read_permission.id)

    assert not manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.READ,
        "file_service",
    )


def test_revoke_nonexistent_permission(
    manager: PermissionManager,
) -> None:
    assert not manager.revoke(uuid4())


def test_permission_is_resource_and_action_specific(
    manager: PermissionManager,
    file_read_permission: Permission,
) -> None:
    manager.grant(file_read_permission)

    assert not manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.DELETE,
        "file_service",
    )

    assert not manager.has_permission(
        PermissionResource.MICROPHONE,
        PermissionAction.READ,
        "file_service",
    )


def test_permission_is_service_specific(
    manager: PermissionManager,
    file_read_permission: Permission,
) -> None:
    manager.grant(file_read_permission)

    assert manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.READ,
        "file_service",
    )

    assert not manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.READ,
        "network_service",
    )


def test_get_active_permissions(
    manager: PermissionManager,
    file_read_permission: Permission,
) -> None:
    manager.grant(file_read_permission)

    active_permissions = manager.get_active_permissions()

    assert len(active_permissions) == 1
    assert active_permissions[0].id == file_read_permission.id


def test_expired_permission_is_not_authorized(
    manager: PermissionManager,
) -> None:
    now = datetime.now(UTC)

    permission = Permission(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        granted_to="file_service",
        scope=PermissionScope.TEMPORARY,
        granted_at=now - timedelta(minutes=10),
        expires_at=now - timedelta(minutes=5),
    )

    manager.grant(permission)

    assert not manager.has_permission(
        PermissionResource.FILE_SYSTEM,
        PermissionAction.READ,
        "file_service",
    )

    assert manager.get_active_permissions() == []


def test_clear_expired_permissions(
    manager: PermissionManager,
) -> None:
    now = datetime.now(UTC)

    expired_permission = Permission(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        granted_to="file_service",
        scope=PermissionScope.TEMPORARY,
        granted_at=now - timedelta(minutes=10),
        expires_at=now - timedelta(minutes=5),
    )

    active_permission = Permission(
        resource=PermissionResource.MICROPHONE,
        action=PermissionAction.ACCESS,
        granted_to="voice_service",
    )

    manager.grant(expired_permission)
    manager.grant(active_permission)

    assert manager.clear_expired_permissions() == 1
    assert len(manager.get_active_permissions()) == 1


def test_clear_session_permissions(
    manager: PermissionManager,
) -> None:
    session_permission = Permission(
        resource=PermissionResource.FILE_SYSTEM,
        action=PermissionAction.READ,
        granted_to="file_service",
        scope=PermissionScope.SESSION,
    )

    permanent_permission = Permission(
        resource=PermissionResource.MICROPHONE,
        action=PermissionAction.ACCESS,
        granted_to="voice_service",
        scope=PermissionScope.PERMANENT,
    )

    manager.grant(session_permission)
    manager.grant(permanent_permission)

    assert manager.clear_session_permissions() == 1

    active_permissions = manager.get_active_permissions()

    assert len(active_permissions) == 1
    assert active_permissions[0].id == permanent_permission.id


def test_temporary_permission_requires_expiration() -> None:
    with pytest.raises(ValidationError):
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.READ,
            granted_to="file_service",
            scope=PermissionScope.TEMPORARY,
        )


def test_non_temporary_permission_rejects_expiration() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValidationError):
        Permission(
            resource=PermissionResource.FILE_SYSTEM,
            action=PermissionAction.READ,
            granted_to="file_service",
            scope=PermissionScope.SESSION,
            expires_at=now + timedelta(minutes=5),
        )
