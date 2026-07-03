"""ASGI middleware.

Cross-cutting request concerns that must wrap every route: correlation-id
propagation and structured access logging. Registered in ``app.main``.
"""

from app.presentation.middleware.request_context import RequestContextMiddleware

__all__ = ["RequestContextMiddleware"]
