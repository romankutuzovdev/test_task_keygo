from __future__ import annotations

from fastapi import Request

from app.repos.base import InternalTaskRepository


def get_repo(request: Request) -> InternalTaskRepository:
    repo = getattr(request.app.state, "repo", None)
    if repo is None:
        raise RuntimeError("Repository is not configured")
    return repo

