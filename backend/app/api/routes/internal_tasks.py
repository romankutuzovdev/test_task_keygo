from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_repo
from app.observability.metrics import (
    set_internal_task_active_count,
    internal_task_create_failed_total,
    internal_task_status_change_failed_total,
)
from app.repos.base import InternalTaskRepository
from app.repos.errors import DuplicateInternalTaskError, InternalTaskNotFoundError
from app.schemas.internal_task import (
    CreateInternalTaskRequest,
    InternalTaskResponse,
    InternalTasksListResponse,
    UpdateInternalTaskStatusRequest,
)


logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/bookings/{booking_id}/internal-tasks",
    response_model=InternalTasksListResponse,
)
async def list_internal_tasks(booking_id: str, repo: InternalTaskRepository = Depends(get_repo)) -> InternalTasksListResponse:
    tasks = await repo.list_by_booking_id(booking_id)
    return InternalTasksListResponse(tasks=tasks)


@router.post(
    "/internal-tasks",
    response_model=InternalTaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_internal_task(
    payload: CreateInternalTaskRequest,
    repo: InternalTaskRepository = Depends(get_repo),
) -> InternalTaskResponse:
    try:
        task = await repo.create(payload)
        active_count = await repo.count_active_tasks()
        set_internal_task_active_count(active_count)
        logger.info(
            "internal_task_created booking_id=%s task_id=%s status=%s",
            payload.booking_id,
            task.id,
            task.status.value,
        )
        return task
    except DuplicateInternalTaskError as e:
        # Business-level error -> 409.
        logger.info(
            "internal_task_create_failed_duplicate booking_id=%s existing_task_id=%s",
            e.booking_id,
            e.existing_task_id,
        )
        internal_task_create_failed_total.inc()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Internal task already exists for this booking",
        ) from e
    except Exception as e:
        logger.exception(
            "internal_task_create_failed booking_id=%s error=%s",
            payload.booking_id,
            type(e).__name__,
        )
        internal_task_create_failed_total.inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create internal task",
        ) from e


@router.patch(
    "/internal-tasks/{task_id}/status",
    response_model=InternalTaskResponse,
)
async def change_internal_task_status(
    task_id: str,
    payload: UpdateInternalTaskStatusRequest,
    repo: InternalTaskRepository = Depends(get_repo),
) -> InternalTaskResponse:
    try:
        result = await repo.update_status(task_id, payload.status)
        active_count = await repo.count_active_tasks()
        set_internal_task_active_count(active_count)
        logger.info(
            "internal_task_status_changed task_id=%s booking_id=%s old_status=%s new_status=%s",
            task_id,
            result.task.booking_id,
            result.old_status.value,
            result.task.status.value,
        )
        return result.task
    except InternalTaskNotFoundError as e:
        logger.info("internal_task_status_change_failed_not_found task_id=%s", e.task_id)
        internal_task_status_change_failed_total.inc()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Internal task not found",
        ) from e
    except Exception as e:
        logger.exception(
            "internal_task_status_change_failed task_id=%s error=%s",
            task_id,
            type(e).__name__,
        )
        internal_task_status_change_failed_total.inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change internal task status",
        ) from e

