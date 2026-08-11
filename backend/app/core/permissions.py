"""
Role-based access control (RBAC) for CASHFLOW OS.

Defines business-level roles, fine-grained permissions, and the
role -> permission mapping used to authorize API operations.

This module deliberately has no dependency on `app.core.security` or
`app.models.business_user`, since those files do not exist yet in the
current build phase. Any object exposing a `.role: BusinessRole`
attribute (structurally matching `HasBusinessRole`) can be used with
`require_permission()`.
"""

from __future__ import annotations

from enum import Enum
from typing import Callable, Protocol, runtime_checkable

from fastapi import HTTPException, status


class BusinessRole(str, Enum):
    """Roles a user can hold within a single business."""

    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class Permission(str, Enum):
    """Granular permissions enforced across the API."""

    MANAGE_BUSINESS = "manage_business"
    MANAGE_USERS = "manage_users"

    VIEW_FINANCIALS = "view_financials"
    MANAGE_ACCOUNTS = "manage_accounts"
    MANAGE_TRANSACTIONS = "manage_transactions"

    MANAGE_CUSTOMERS = "manage_customers"
    MANAGE_INVOICES = "manage_invoices"
    MANAGE_SUPPLIERS = "manage_suppliers"
    MANAGE_OBLIGATIONS = "manage_obligations"
    MANAGE_EXPENSES = "manage_expenses"

    VIEW_CASHFLOW = "view_cashflow"
    VIEW_FORECASTS = "view_forecasts"
    VIEW_DIAGNOSIS = "view_diagnosis"

    MANAGE_RECOMMENDATIONS = "manage_recommendations"
    EXECUTE_ACTIONS = "execute_actions"
    MANAGE_FINANCING = "manage_financing"

    MANAGE_CONSENTS = "manage_consents"
    VIEW_AUDIT_LOG = "view_audit_log"


# Permissions granted to each role. Higher roles are NOT assumed to
# automatically inherit lower-role permissions — each role's set is
# explicit to avoid accidental over-authorization.
ROLE_PERMISSIONS: dict[BusinessRole, frozenset[Permission]] = {
    BusinessRole.OWNER: frozenset(Permission),
    BusinessRole.ADMIN: frozenset(
        {
            Permission.MANAGE_USERS,
            Permission.VIEW_FINANCIALS,
            Permission.MANAGE_ACCOUNTS,
            Permission.MANAGE_TRANSACTIONS,
            Permission.MANAGE_CUSTOMERS,
            Permission.MANAGE_INVOICES,
            Permission.MANAGE_SUPPLIERS,
            Permission.MANAGE_OBLIGATIONS,
            Permission.MANAGE_EXPENSES,
            Permission.VIEW_CASHFLOW,
            Permission.VIEW_FORECASTS,
            Permission.VIEW_DIAGNOSIS,
            Permission.MANAGE_RECOMMENDATIONS,
            Permission.EXECUTE_ACTIONS,
            Permission.MANAGE_FINANCING,
            Permission.MANAGE_CONSENTS,
            Permission.VIEW_AUDIT_LOG,
        }
    ),
    BusinessRole.MEMBER: frozenset(
        {
            Permission.VIEW_FINANCIALS,
            Permission.MANAGE_TRANSACTIONS,
            Permission.MANAGE_CUSTOMERS,
            Permission.MANAGE_INVOICES,
            Permission.MANAGE_SUPPLIERS,
            Permission.MANAGE_OBLIGATIONS,
            Permission.MANAGE_EXPENSES,
            Permission.VIEW_CASHFLOW,
            Permission.VIEW_FORECASTS,
            Permission.VIEW_DIAGNOSIS,
            Permission.MANAGE_RECOMMENDATIONS,
            Permission.EXECUTE_ACTIONS,
        }
    ),
    BusinessRole.VIEWER: frozenset(
        {
            Permission.VIEW_FINANCIALS,
            Permission.VIEW_CASHFLOW,
            Permission.VIEW_FORECASTS,
            Permission.VIEW_DIAGNOSIS,
        }
    ),
}


@runtime_checkable
class HasBusinessRole(Protocol):
    """Structural type for any object exposing a business role.

    `app.models.business_user.BusinessUser` (once created) is expected
    to satisfy this protocol via its `role` attribute.
    """

    role: BusinessRole


def has_permission(role: BusinessRole, permission: Permission) -> bool:
    """Return True if the given role grants the given permission."""
    return permission in ROLE_PERMISSIONS.get(role, frozenset())


def require_permission(
    permission: Permission,
) -> Callable[[HasBusinessRole], HasBusinessRole]:
    """FastAPI dependency factory enforcing a single permission.

    Usage (once `get_current_business_user` exists in
    `app.core.security`):

        @router.post("/invoices")
        def create_invoice(
            current_user: BusinessUser = Depends(get_current_business_user),
            _: BusinessUser = Depends(require_permission(Permission.MANAGE_INVOICES)),
        ):
            ...

    Raises:
        HTTPException(403): if the current user's role lacks the
        required permission.
    """

    def _check(current_business_user: HasBusinessRole) -> HasBusinessRole:
        if not has_permission(current_business_user.role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission: {permission.value}",
            )
        return current_business_user

    return _check


def require_any_permission(
    *permissions: Permission,
) -> Callable[[HasBusinessRole], HasBusinessRole]:
    """FastAPI dependency factory enforcing at least one of several permissions."""

    def _check(current_business_user: HasBusinessRole) -> HasBusinessRole:
        if not any(
            has_permission(current_business_user.role, permission)
            for permission in permissions
        ):
            required = ", ".join(p.value for p in permissions)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission (any of): {required}",
            )
        return current_business_user

    return _check


def require_role(
    *allowed_roles: BusinessRole,
) -> Callable[[HasBusinessRole], HasBusinessRole]:
    """FastAPI dependency factory enforcing membership in a set of roles."""

    def _check(current_business_user: HasBusinessRole) -> HasBusinessRole:
        if current_business_user.role not in allowed_roles:
            allowed = ", ".join(r.value for r in allowed_roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of the following roles: {allowed}",
            )
        return current_business_user

    return _check