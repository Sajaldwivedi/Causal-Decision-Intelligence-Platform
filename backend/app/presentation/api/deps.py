"""Composition root — FastAPI dependency providers.

This module is where abstractions meet implementations. Infrastructure objects
created once at startup (``Database``, ``RedisCache``) live on ``app.state``;
these providers read them and assemble the concrete probes/use-cases/services
that routers depend on. Because routers depend only on the results of these
providers, swapping an implementation (or injecting a fake in tests) requires no
changes to the routers themselves.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services import SystemInfoService
from app.application.use_cases import CheckSystemHealthUseCase
from app.core.config import Settings
from app.domain.repositories.health_probe import HealthProbe
from app.infrastructure.cache import RedisCache, RedisHealthProbe
from app.infrastructure.database import Database, DatabaseHealthProbe
from app.infrastructure.database.session import session_scope


def get_settings(request: Request) -> Settings:
    """Return the application settings stored on app state."""
    settings: Settings = request.app.state.settings
    return settings


def get_database(request: Request) -> Database:
    """Return the process-wide database manager."""
    database: Database = request.app.state.database
    return database


def get_redis(request: Request) -> RedisCache:
    """Return the process-wide Redis manager."""
    redis: RedisCache = request.app.state.redis
    return redis


async def get_db_session(
    database: Annotated[Database, Depends(get_database)],
) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped, transactional database session."""
    async with session_scope(database.session_factory) as session:
        yield session


def get_health_probes(
    database: Annotated[Database, Depends(get_database)],
    redis: Annotated[RedisCache, Depends(get_redis)],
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


# Reusable typed aliases keep router signatures concise and self-documenting.
SettingsDep = Annotated[Settings, Depends(get_settings)]
DbSessionDep = Annotated[AsyncSession, Depends(get_db_session)]
CheckSystemHealthDep = Annotated[
    CheckSystemHealthUseCase, Depends(get_check_system_health_use_case)
]
SystemInfoServiceDep = Annotated[SystemInfoService, Depends(get_system_info_service)]
