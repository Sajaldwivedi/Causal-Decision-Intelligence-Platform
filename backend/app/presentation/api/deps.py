"""Composition root — FastAPI dependency providers.

This module is where abstractions meet implementations. Infrastructure objects
created once at startup (``Database``, ``RedisClient``) live on ``app.state``;
these providers read them and assemble the concrete probes/use-cases/services
that routers depend on. Because routers depend only on the results of these
providers, swapping an implementation (or injecting a fake in tests) requires no
changes to the routers themselves.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.authorization.authorization_service import AuthorizationService
from app.application.services.system_info_service import SystemInfoService
from app.application.use_cases.auth import (
    GetCurrentUserUseCase,
    LoginUserUseCase,
    LogoutUserUseCase,
    RefreshAccessTokenUseCase,
    RegisterUserUseCase,
)
from app.application.use_cases.check_system_health import CheckSystemHealthUseCase
from app.application.use_cases.tenancy import (
    CreateOrganizationUseCase,
    CreateProjectUseCase,
    CreateWorkspaceUseCase,
    ListOrganizationsUseCase,
    ListProjectsUseCase,
    ListWorkspacesUseCase,
)
from app.core.config import Settings
from app.domain.ports.health_probe import HealthProbe
from app.domain.repositories.audit_log_repository import AuditLogRepository
from app.domain.repositories.membership_repository import MembershipRepository
from app.domain.repositories.organization_repository import OrganizationRepository
from app.domain.repositories.project_repository import ProjectRepository
from app.domain.repositories.refresh_token_repository import RefreshTokenRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.workspace_repository import WorkspaceRepository
from app.domain.value_objects.tenant import TenantContext
from app.infrastructure.cache import RedisClient, RedisHealthProbe
from app.infrastructure.database import Database, DatabaseHealthProbe
from app.infrastructure.database.repositories.identity_repositories import (
    SqlAlchemyAuditLogRepository,
    SqlAlchemyMembershipRepository,
    SqlAlchemyOrganizationRepository,
    SqlAlchemyProjectRepository,
    SqlAlchemyRefreshTokenRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyWorkspaceRepository,
)
from app.infrastructure.database.session import session_scope
from app.infrastructure.security.jwt_service import JwtService
from app.infrastructure.security.password_service import PasswordService
from app.infrastructure.security.refresh_token_service import RefreshTokenService
from app.shared.exceptions import AuthenticationError, BusinessValidationError, ForbiddenError


def get_settings(request: Request) -> Settings:
    """Return the application settings stored on app state."""
    settings: Settings = request.app.state.settings
    return settings


def get_database(request: Request) -> Database:
    """Return the process-wide database manager."""
    database: Database = request.app.state.database
    return database


def get_redis(request: Request) -> RedisClient:
    """Return the process-wide Redis client manager."""
    redis: RedisClient = request.app.state.redis
    return redis


async def get_db_session(
    database: Annotated[Database, Depends(get_database)],
) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped, transactional database session."""
    async with session_scope(database.session_factory) as session:
        yield session


def get_health_probes(
    database: Annotated[Database, Depends(get_database)],
    redis: Annotated[RedisClient, Depends(get_redis)],
) -> list[HealthProbe]:
    """Assemble the set of dependency probes to include in readiness checks."""
    return [
        DatabaseHealthProbe(database.engine),
        RedisHealthProbe(redis.client),
    ]


def get_check_system_health_use_case(
    probes: Annotated[list[HealthProbe], Depends(get_health_probes)],
) -> CheckSystemHealthUseCase:
    """Provide the system-health use-case wired with all probes."""
    return CheckSystemHealthUseCase(probes)


def get_system_info_service(
    settings: Annotated[Settings, Depends(get_settings)],
) -> SystemInfoService:
    """Provide the service exposing static system metadata."""
    return SystemInfoService(settings)


# --- Identity repositories ---------------------------------------------------


def get_user_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> UserRepository:
    return SqlAlchemyUserRepository(session)


def get_organization_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> OrganizationRepository:
    return SqlAlchemyOrganizationRepository(session)


def get_membership_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> MembershipRepository:
    return SqlAlchemyMembershipRepository(session)


def get_workspace_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> WorkspaceRepository:
    return SqlAlchemyWorkspaceRepository(session)


def get_project_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ProjectRepository:
    return SqlAlchemyProjectRepository(session)


def get_refresh_token_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> RefreshTokenRepository:
    return SqlAlchemyRefreshTokenRepository(session)


def get_audit_log_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> AuditLogRepository:
    return SqlAlchemyAuditLogRepository(session)


# --- Security services -------------------------------------------------------


def get_password_service() -> PasswordService:
    return PasswordService()


def get_jwt_service(settings: Annotated[Settings, Depends(get_settings)]) -> JwtService:
    return JwtService(settings)


def get_refresh_token_service(
    settings: Annotated[Settings, Depends(get_settings)],
    repository: Annotated[RefreshTokenRepository, Depends(get_refresh_token_repository)],
) -> RefreshTokenService:
    return RefreshTokenService(settings, repository)


def get_authorization_service() -> AuthorizationService:
    return AuthorizationService()


# --- Auth use cases ----------------------------------------------------------


def get_register_user_use_case(
    users: Annotated[UserRepository, Depends(get_user_repository)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
    passwords: Annotated[PasswordService, Depends(get_password_service)],
) -> RegisterUserUseCase:
    return RegisterUserUseCase(users, audit_logs, passwords)


def get_login_user_use_case(
    users: Annotated[UserRepository, Depends(get_user_repository)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
    passwords: Annotated[PasswordService, Depends(get_password_service)],
    jwt_service: Annotated[JwtService, Depends(get_jwt_service)],
    refresh_tokens: Annotated[RefreshTokenService, Depends(get_refresh_token_service)],
) -> LoginUserUseCase:
    return LoginUserUseCase(users, audit_logs, passwords, jwt_service, refresh_tokens)


def get_refresh_access_token_use_case(
    users: Annotated[UserRepository, Depends(get_user_repository)],
    jwt_service: Annotated[JwtService, Depends(get_jwt_service)],
    refresh_tokens: Annotated[RefreshTokenService, Depends(get_refresh_token_service)],
) -> RefreshAccessTokenUseCase:
    return RefreshAccessTokenUseCase(users, jwt_service, refresh_tokens)


def get_logout_user_use_case(
    refresh_tokens: Annotated[RefreshTokenService, Depends(get_refresh_token_service)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> LogoutUserUseCase:
    return LogoutUserUseCase(refresh_tokens, audit_logs)


def get_current_user_use_case(
    users: Annotated[UserRepository, Depends(get_user_repository)],
) -> GetCurrentUserUseCase:
    return GetCurrentUserUseCase(users)


async def get_current_user_id(
    request: Request,
    jwt_service: Annotated[JwtService, Depends(get_jwt_service)],
) -> UUID:
    """Extract and validate the bearer access token."""
    auth_header = request.headers.get("Authorization")
    if auth_header is None or not auth_header.startswith("Bearer "):
        raise AuthenticationError("Missing or invalid authorization header.")
    token = auth_header.removeprefix("Bearer ").strip()
    if not token:
        raise AuthenticationError("Missing or invalid authorization header.")
    payload = jwt_service.decode_access_token(token)
    return UUID(payload["sub"])


async def get_tenant_context(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    memberships: Annotated[MembershipRepository, Depends(get_membership_repository)],
    organization_id: Annotated[UUID | None, Header(alias="X-Organization-ID")] = None,
) -> TenantContext:
    """Resolve organization-scoped tenant context from the active org header."""
    if organization_id is None:
        raise BusinessValidationError("X-Organization-ID header is required.")
    membership = await memberships.get_membership(
        user_id=user_id,
        organization_id=organization_id,
    )
    if membership is None or not membership.is_active:
        raise ForbiddenError("You are not a member of this organization.")
    return TenantContext(
        user_id=user_id,
        organization_id=organization_id,
        role=membership.role,
    )


# --- Tenancy use cases -------------------------------------------------------


def get_create_organization_use_case(
    organizations: Annotated[OrganizationRepository, Depends(get_organization_repository)],
    memberships: Annotated[MembershipRepository, Depends(get_membership_repository)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> CreateOrganizationUseCase:
    return CreateOrganizationUseCase(organizations, memberships, audit_logs)


def get_list_organizations_use_case(
    organizations: Annotated[OrganizationRepository, Depends(get_organization_repository)],
    memberships: Annotated[MembershipRepository, Depends(get_membership_repository)],
) -> ListOrganizationsUseCase:
    return ListOrganizationsUseCase(organizations, memberships)


def get_create_workspace_use_case(
    workspaces: Annotated[WorkspaceRepository, Depends(get_workspace_repository)],
    authorization: Annotated[AuthorizationService, Depends(get_authorization_service)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> CreateWorkspaceUseCase:
    return CreateWorkspaceUseCase(workspaces, authorization, audit_logs)


def get_list_workspaces_use_case(
    workspaces: Annotated[WorkspaceRepository, Depends(get_workspace_repository)],
    authorization: Annotated[AuthorizationService, Depends(get_authorization_service)],
) -> ListWorkspacesUseCase:
    return ListWorkspacesUseCase(workspaces, authorization)


def get_create_project_use_case(
    workspaces: Annotated[WorkspaceRepository, Depends(get_workspace_repository)],
    projects: Annotated[ProjectRepository, Depends(get_project_repository)],
    authorization: Annotated[AuthorizationService, Depends(get_authorization_service)],
    audit_logs: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> CreateProjectUseCase:
    return CreateProjectUseCase(workspaces, projects, authorization, audit_logs)


def get_list_projects_use_case(
    workspaces: Annotated[WorkspaceRepository, Depends(get_workspace_repository)],
    projects: Annotated[ProjectRepository, Depends(get_project_repository)],
    authorization: Annotated[AuthorizationService, Depends(get_authorization_service)],
) -> ListProjectsUseCase:
    return ListProjectsUseCase(workspaces, projects, authorization)


async def get_optional_current_user_id(
    request: Request,
    jwt_service: Annotated[JwtService, Depends(get_jwt_service)],
) -> UUID | None:
    """Return the user id when a valid bearer token is present, else None."""
    auth_header = request.headers.get("Authorization")
    if auth_header is None or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.removeprefix("Bearer ").strip()
    if not token:
        return None
    try:
        payload = jwt_service.decode_access_token(token)
        return UUID(payload["sub"])
    except AuthenticationError:
        return None


OptionalCurrentUserIdDep = Annotated[UUID | None, Depends(get_optional_current_user_id)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
CheckSystemHealthDep = Annotated[
    CheckSystemHealthUseCase, Depends(get_check_system_health_use_case)
]
SystemInfoServiceDep = Annotated[SystemInfoService, Depends(get_system_info_service)]
RegisterUserDep = Annotated[RegisterUserUseCase, Depends(get_register_user_use_case)]
LoginUserDep = Annotated[LoginUserUseCase, Depends(get_login_user_use_case)]
RefreshAccessTokenDep = Annotated[
    RefreshAccessTokenUseCase, Depends(get_refresh_access_token_use_case)
]
LogoutUserDep = Annotated[LogoutUserUseCase, Depends(get_logout_user_use_case)]
GetCurrentUserDep = Annotated[GetCurrentUserUseCase, Depends(get_current_user_use_case)]
CurrentUserIdDep = Annotated[UUID, Depends(get_current_user_id)]
TenantContextDep = Annotated[TenantContext, Depends(get_tenant_context)]
CreateOrganizationDep = Annotated[
    CreateOrganizationUseCase, Depends(get_create_organization_use_case)
]
ListOrganizationsDep = Annotated[
    ListOrganizationsUseCase, Depends(get_list_organizations_use_case)
]
CreateWorkspaceDep = Annotated[CreateWorkspaceUseCase, Depends(get_create_workspace_use_case)]
ListWorkspacesDep = Annotated[ListWorkspacesUseCase, Depends(get_list_workspaces_use_case)]
CreateProjectDep = Annotated[CreateProjectUseCase, Depends(get_create_project_use_case)]
ListProjectsDep = Annotated[ListProjectsUseCase, Depends(get_list_projects_use_case)]
