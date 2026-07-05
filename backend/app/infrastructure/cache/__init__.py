"""Redis infrastructure.

Provides connection lifecycle management and a health probe. Caching itself is
**not** implemented in this phase — only the connection foundation exists so
later phases can add caching, rate limiting, or queues without re-plumbing.
"""

from app.infrastructure.cache.health import RedisHealthProbe
from app.infrastructure.cache.redis import RedisClient

__all__ = ["RedisClient", "RedisHealthProbe"]
