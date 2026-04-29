from __future__ import annotations

from abc import ABC, abstractmethod

from app.schemas.internal_task import (
    CreateInternalTaskRequest,
    InternalTaskResponse,
    InternalTaskStatus,
    InternalTaskStatusChangeResponse,
)


class InternalTaskRepository(ABC):
    @abstractmethod
    async def list_by_booking_id(self, booking_id: str) -> list[InternalTaskResponse]:
        raise NotImplementedError

    @abstractmethod
    async def create(self, data: CreateInternalTaskRequest) -> InternalTaskResponse:
        raise NotImplementedError

    @abstractmethod
    async def update_status(
        self, task_id: str, status: InternalTaskStatus
    ) -> InternalTaskStatusChangeResponse:
        raise NotImplementedError

    @abstractmethod
    async def count_active_tasks(self) -> int:
        raise NotImplementedError

