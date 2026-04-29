from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class InternalTaskStatus(str, Enum):
    active = "active"
    resolved = "resolved"


class CreateInternalTaskRequest(BaseModel):
    booking_id: str = Field(min_length=1, max_length=64)
    reason: str = Field(min_length=3, max_length=2000)
    created_by: Optional[str] = Field(default=None, min_length=1, max_length=128)


class UpdateInternalTaskStatusRequest(BaseModel):
    status: InternalTaskStatus


class InternalTaskResponse(BaseModel):
    id: str
    booking_id: str
    reason: str
    status: InternalTaskStatus
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def now_utc() -> datetime:
        return datetime.now(timezone.utc)


class InternalTasksListResponse(BaseModel):
    tasks: list[InternalTaskResponse]


class InternalTaskStatusChangeResponse(BaseModel):
    task: InternalTaskResponse
    old_status: InternalTaskStatus

