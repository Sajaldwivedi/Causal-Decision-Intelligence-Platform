"""Aggregate router for API v1.

Individual feature routers register here. Keeping a single aggregation point
means ``app.main`` mounts one router and version wiring stays in one place.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.presentation.api.v1.routers.health import router as health_router
from app.presentation.api.v1.routers.meta import router as meta_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(meta_router)
