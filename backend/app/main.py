"""Application entrypoint and composition root.

Builds the FastAPI application via a factory (``create_app``) so tests can
construct isolated instances. Infrastructure with a lifecycle (database engine,
Redis client) is created on startup and disposed on shutdown using the ASGI
lifespan protocol, and stored on ``app.state`` for the DI providers to read.

Run with: ``uvicorn app.main:create_app --factory``
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from starlette.middleware.cors import CORSMiddleware

from app.presentation.rate_limit import limiter

from app import __version__
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger
from app.infrastructure.cache import RedisClient
from app.infrastructure.database import Database
from app.presentation.api.routers import system_router
from app.presentation.api.v1 import api_v1_router
from app.presentation.errors import register_exception_handlers
from app.presentation.middleware import RequestContextMiddleware, SecurityHeadersMiddleware

_logger = get_logger(__name__)

# Explicit CORS allowlists — never use wildcard methods/headers with credentials.
_CORS_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
_CORS_HEADERS = ["Authorization", "Content-Type", "X-Organization-ID", "X-Request-ID"]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage startup/shutdown of stateful infrastructure."""
    settings: Settings = app.state.settings
    _logger.info("application_startup", environment=settings.environment.value)

    database = Database(settings)
    redis = RedisClient(settings)
    app.state.database = database
    app.state.redis = redis

    try:
        yield
    finally:
        await redis.close()
        await database.dispose()
        _logger.info("application_shutdown")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure a FastAPI application instance."""
    settings = settings or get_settings()
    configure_logging(settings)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description="AI-Powered Decision Intelligence Platform",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        openapi_url="/openapi.json" if settings.debug else None,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.limiter = limiter
    from slowapi import _rate_limit_exceeded_handler

    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]

    _configure_middleware(app, settings)
    register_exception_handlers(app)
    _register_routers(app, settings)

    return app


def _configure_middleware(app: FastAPI, settings: Settings) -> None:
    """Attach middleware. Order matters: outermost is added last."""
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=_CORS_METHODS,
            allow_headers=_CORS_HEADERS,
        )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestContextMiddleware)


def _register_routers(app: FastAPI, settings: Settings) -> None:
    """Mount operational (root) and versioned routers."""
    app.include_router(system_router)
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
