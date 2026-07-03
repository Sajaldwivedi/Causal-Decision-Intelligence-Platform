"""Shared pytest fixtures.

Provides an app instance built from deterministic test settings and an async
HTTP client bound to it via ASGI transport. Dependency providers are overridden
so tests never touch a real database or Redis.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Environment, LogFormat, Settings
from app.main import create_app
from tests.fakes import FakeHealthProbe


@pytest.fixture
def settings() -> Settings:
    """Deterministic settings for tests (no external services required)."""
    return Settings(
        environment=Environment.DEVELOPMENT,
        debug=True,
        log_format=LogFormat.CONSOLE,
        cors_origins=[],
    )


@pytest.fixture
def app(settings: Settings) -> Iterator[object]:
    """A FastAPI app configured for testing.

    The lifespan is intentionally not run: infrastructure clients are lazy and
    the DI providers exercised by tests are overridden per-test, so no real
    connections are opened.
    """
    application = create_app(settings)
    yield application


@pytest.fixture
async def client(app: object) -> AsyncIterator[AsyncClient]:
    """Async HTTP client bound to the ASGI app."""
    transport = ASGITransport(app=app)  # type: ignore[arg-type]
    async with AsyncClient(transport=transport, base_url="http://testserver") as http_client:
        yield http_client


@pytest.fixture
def fake_probe_factory() -> type[FakeHealthProbe]:
    """Expose the fake probe class for tests that build custom probe sets."""
    return FakeHealthProbe
