from __future__ import annotations

from fastapi import APIRouter

from app.api.routes.internal_tasks import router as internal_tasks_router

api_router = APIRouter()

api_router.include_router(internal_tasks_router)

