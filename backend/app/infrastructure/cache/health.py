"""Redis health probe.

Issues a ``PING`` and measures latency. Implements the domain
:class:`HealthProbe` port.
"""

from __future__ import annotations

import time

from redis.asyncio import Redis

from app.domain.entities.health import ComponentHealth, HealthStatus
from app.domain.repositories.health_probe import HealthProbe

_COMPONENT_NAME = "redis"


class RedisHealthProbe(HealthProbe):
    """Checks Redis connectivity via ``PING``."""

    def __init__(self, client: Redis) -> None:
        self._client = client

    @property
    def component_name(self) -> str:
        return _COMPONENT_NAME

    async def check(self) -> ComponentHealth:
        start = time.perf_counter()
        try:
            await self._client.ping()
        except Exception as exc:  # report failures, never raise from a probe
            return ComponentHealth(
                name=self.component_name,
                status=HealthStatus.UNHEALTHY,
                detail=f"{type(exc).__name__}: {exc}",
            )
        latency_ms = (time.perf_counter() - start) * 1000
        return ComponentHealth(
            name=self.component_name,
            status=HealthStatus.HEALTHY,
            latency_ms=round(latency_ms, 2),
        )
