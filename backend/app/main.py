from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.observability.logging import setup_logging
from app.observability.metrics import metrics_endpoint
from app.observability.sentry import init_sentry
from app.repos.in_memory import InMemoryInternalTaskRepository


logger = logging.getLogger(__name__)


def create_app(repo=None) -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)
    init_sentry(settings.sentry_dsn)

    if repo is None:
        if settings.internal_tasks_repo == "mongo":
            # Lazy import to avoid requiring Mongo dependencies in tests.
            from app.repos.mongo import MongoInternalTaskRepository

            repo = MongoInternalTaskRepository(
                mongo_uri=settings.mongo_uri or "",
                mongo_db=settings.mongo_db,
                mongo_collection=settings.mongo_collection,
            )
        else:
            repo = InMemoryInternalTaskRepository()

    app = FastAPI(title="Internal Tasks Demo API")
    app.state.repo = repo

    # Frontend runs on a different port (Next.js), so allow browser requests.
    # For a real product you'd restrict this to exact origins.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:3001",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    if settings.enable_metrics:
        app.get("/metrics")(metrics_endpoint)

    logger.info("app_started repo_type=%s metrics=%s", settings.internal_tasks_repo, settings.enable_metrics)
    return app


app = create_app()

