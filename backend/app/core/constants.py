"""Application-wide constants.

Centralising magic strings/numbers here keeps them discoverable and prevents
duplication. Anything that would otherwise be a hardcoded literal in more than
one place belongs in this module.
"""

from __future__ import annotations

from typing import Final

# HTTP header carrying the correlation id across the request lifecycle.
REQUEST_ID_HEADER: Final[str] = "X-Request-ID"

# Key used for the request id in log context and error payloads.
REQUEST_ID_LOG_KEY: Final[str] = "request_id"

# Default timeout (seconds) for datastore health probes.
HEALTH_PROBE_TIMEOUT_SECONDS: Final[float] = 2.0

# Generic client-facing message when a health probe fails (never expose internals).
HEALTH_PROBE_FAILURE_DETAIL: Final[str] = "Dependency unavailable"

# Maximum length for inbound correlation IDs.
REQUEST_ID_MAX_LENGTH: Final[int] = 128
