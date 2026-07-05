"""Centralized authorization — the only place role checks should occur."""

from __future__ import annotations

from app.domain.value_objects.role import ROLE_PERMISSIONS, MembershipRole, Permission
from app.shared.exceptions import ForbiddenError


class AuthorizationService:
    """Evaluate RBAC permissions for organization-scoped operations."""

    def require_permission(self, role: MembershipRole, permission: Permission) -> None:
        allowed = ROLE_PERMISSIONS.get(role, frozenset())
        if permission not in allowed:
            raise ForbiddenError(f"Missing permission: {permission.value}")

    def has_permission(self, role: MembershipRole, permission: Permission) -> bool:
        return permission in ROLE_PERMISSIONS.get(role, frozenset())
