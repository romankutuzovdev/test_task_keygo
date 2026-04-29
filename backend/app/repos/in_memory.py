from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.repos.base import InternalTaskRepository
from app.repos.errors import DuplicateInternalTaskError, InternalTaskNotFoundError
from app.schemas.internal_task import (
    CreateInternalTaskRequest,
    InternalTaskResponse,
    InternalTaskStatus,
    InternalTaskStatusChangeResponse,
)


class InMemoryInternalTaskRepository(InternalTaskRepository):
    def __init__(self) -> None:
        self._tasks_by_id: dict[str, InternalTaskResponse] = {}
        self._task_id_by_booking_id: dict[str, str] = {}

    async def list_by_booking_id(self, booking_id: str) -> list[InternalTaskResponse]:
        task_id = self._task_id_by_booking_id.get(booking_id)
        if not task_id:
            return []
        task = self._tasks_by_id.get(task_id)
        return [task] if task else []

    async def create(self, data: CreateInternalTaskRequest) -> InternalTaskResponse:
        existing_task_id = self._task_id_by_booking_id.get(data.booking_id)
        if existing_task_id:
            raise DuplicateInternalTaskError(data.booking_id, existing_task_id)

        task_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        task = InternalTaskResponse(
            id=task_id,
            booking_id=data.booking_id,
            reason=data.reason,
            status=InternalTaskStatus.active,
            created_at=now,
            updated_at=now,
        )
        self._tasks_by_id[task_id] = task
        self._task_id_by_booking_id[data.booking_id] = task_id
        return task

    async def update_status(
        self, task_id: str, status: InternalTaskStatus
    ) -> InternalTaskStatusChangeResponse:
        task = self._tasks_by_id.get(task_id)
        if not task:
            raise InternalTaskNotFoundError(task_id)

        old_status = task.status
        updated = task.model_copy(update={"status": status, "updated_at": datetime.now(timezone.utc)})
        self._tasks_by_id[task_id] = updated
        return InternalTaskStatusChangeResponse(task=updated, old_status=old_status)

    async def count_active_tasks(self) -> int:
        return sum(1 for t in self._tasks_by_id.values() if t.status == InternalTaskStatus.active)

