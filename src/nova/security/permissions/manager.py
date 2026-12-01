from threading import RLock
from uuid import UUID

from nova.security.permissions.models import (
    Permission,
    PermissionAction,
    PermissionResource,
    PermissionScope,
)


class PermissionManager:
    """Thread-safe in-memory manager for NOVA permissions."""

    def __init__(self) -> None:
        self._permissions: dict[UUID, Permission] = {}
        self._lock = RLock()

    def grant(self, permission: Permission) -> None:
        with self._lock:
            self._permissions[permission.id] = permission

    def revoke(self, permission_id: UUID) -> bool:
        with self._lock:
            return self._permissions.pop(permission_id, None) is not None

    def has_permission(
        self,
        resource: PermissionResource,
        action: PermissionAction,
        requested_by: str,
    ) -> bool:
        with self._lock:
            return any(
                permission.resource == resource
                and permission.action == action
                and permission.granted_to == requested_by
                and not permission.is_expired()
                for permission in self._permissions.values()
            )

    def get_active_permissions(self) -> list[Permission]:
        with self._lock:
            return [
                permission
                for permission in self._permissions.values()
                if not permission.is_expired()
            ]

    def clear_session_permissions(self) -> int:
        with self._lock:
            session_ids = [
                permission_id
                for permission_id, permission in self._permissions.items()
                if permission.scope == PermissionScope.SESSION
            ]

            for permission_id in session_ids:
                del self._permissions[permission_id]

            return len(session_ids)

    def clear_expired_permissions(self) -> int:
        with self._lock:
            expired_ids = [
                permission_id
                for permission_id, permission in self._permissions.items()
                if permission.is_expired()
            ]

            for permission_id in expired_ids:
                del self._permissions[permission_id]

            return len(expired_ids)
