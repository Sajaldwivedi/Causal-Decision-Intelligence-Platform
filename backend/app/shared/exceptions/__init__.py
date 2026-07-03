"""Application exception hierarchy.

All domain/application errors derive from :class:`DelphiError`, giving the
presentation layer a single, structured way to translate failures into HTTP
responses (see ``app.presentation.errors``). Raising these instead of ad-hoc
``HTTPException`` keeps inner layers framework-agnostic.
"""

from app.shared.exceptions.base import (
    ConflictError,
    DelphiError,
    NotFoundError,
    ServiceUnavailableError,
    ValidationError,
)

__all__ = [
    "ConflictError",
    "DelphiError",
    "NotFoundError",
    "ServiceUnavailableError",
    "ValidationError",
]
