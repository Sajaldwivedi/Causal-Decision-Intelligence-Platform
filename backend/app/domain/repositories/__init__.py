"""Repository/port interfaces — abstractions implemented by infrastructure.

Following the Dependency Inversion Principle, the domain declares the contracts
it needs (as ``abc.ABC`` interfaces) without knowing their implementation.
Infrastructure provides concrete adapters; the composition root wires them in.
"""

from app.domain.repositories.health_probe import HealthProbe

__all__ = ["HealthProbe"]
