from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Settings:
    env: str
    internal_tasks_repo: str
    mongo_uri: Optional[str]
    mongo_db: str
    mongo_collection: str
    sentry_dsn: Optional[str]
    log_level: str
    enable_metrics: bool


def get_settings() -> Settings:
    return Settings(
        env=os.getenv("ENV", "development"),
        internal_tasks_repo=os.getenv("INTERNAL_TASKS_REPO", "in_memory"),
        mongo_uri=os.getenv("MONGO_URI"),
        mongo_db=os.getenv("MONGO_DB", "keygo"),
        mongo_collection=os.getenv("MONGO_COLLECTION", "internal_tasks"),
        sentry_dsn=os.getenv("SENTRY_DSN"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        enable_metrics=os.getenv("ENABLE_METRICS", "true").lower() in {"1", "true", "yes"},
    )

