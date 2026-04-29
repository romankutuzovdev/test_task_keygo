from __future__ import annotations

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import DuplicateKeyError

from app.repos.base import InternalTaskRepository
from app.repos.errors import DuplicateInternalTaskError, InternalTaskNotFoundError
from app.schemas.internal_task import (
    CreateInternalTaskRequest,
    InternalTaskResponse,
    InternalTaskStatus,
    InternalTaskStatusChangeResponse,
)


class MongoInternalTaskRepository(InternalTaskRepository):
    def __init__(
        self,
        mongo_uri: str,
        mongo_db: str,
        mongo_collection: str,
    ) -> None:
        self._client = AsyncIOMotorClient(mongo_uri)
        self._collection = self._client[mongo_db][mongo_collection]
        self._indexes_ready = False

    async def _ensure_indexes(self) -> None:
        if self._indexes_ready:
            return
        # Ensure one internal task per booking_id.
        await self._collection.create_index("booking_id", unique=True)
        self._indexes_ready = True

    async def list_by_booking_id(self, booking_id: str) -> list[InternalTaskResponse]:
        await self._ensure_indexes()
        cursor = (
            self._collection.find({"booking_id": booking_id})
            .sort("created_at", -1)
        )
        result: list[InternalTaskResponse] = []
        async for doc in cursor:
            result.append(
                InternalTaskResponse(
                    id=str(doc["_id"]),
                    booking_id=doc["booking_id"],
                    reason=doc["reason"],
                    status=InternalTaskStatus(doc["status"]),
                    created_at=doc["created_at"],
                    updated_at=doc["updated_at"],
                )
            )
        return result

    async def create(self, data: CreateInternalTaskRequest) -> InternalTaskResponse:
        await self._ensure_indexes()
        now = datetime.now(timezone.utc)
        doc = {
            "booking_id": data.booking_id,
            "reason": data.reason,
            "status": InternalTaskStatus.active.value,
            "created_at": now,
            "updated_at": now,
        }
        try:
            insert_res = await self._collection.insert_one(doc)
        except DuplicateKeyError:
            existing = await self._collection.find_one({"booking_id": data.booking_id}, {"_id": 1})
            existing_task_id = str(existing["_id"]) if existing and existing.get("_id") else "unknown"
            raise DuplicateInternalTaskError(data.booking_id, existing_task_id)

        return InternalTaskResponse(
            id=str(insert_res.inserted_id),
            booking_id=data.booking_id,
            reason=data.reason,
            status=InternalTaskStatus.active,
            created_at=now,
            updated_at=now,
        )

    async def update_status(
        self, task_id: str, status: InternalTaskStatus
    ) -> InternalTaskStatusChangeResponse:
        await self._ensure_indexes()
        from bson import ObjectId

        try:
            object_id = ObjectId(task_id)
        except Exception:
            raise InternalTaskNotFoundError(task_id)

        # Get current doc to capture previous status.
        old_doc = await self._collection.find_one({"_id": object_id}, {"status": 1})
        if not old_doc:
            raise InternalTaskNotFoundError(task_id)
        old_status = InternalTaskStatus(old_doc["status"])

        updated = await self._collection.find_one_and_update(
            {"_id": object_id},
            {"$set": {"status": status.value, "updated_at": datetime.now(timezone.utc)}},
            return_document=True,
        )
        if not updated:
            raise InternalTaskNotFoundError(task_id)

        task = InternalTaskResponse(
            id=str(updated["_id"]),
            booking_id=updated["booking_id"],
            reason=updated["reason"],
            status=InternalTaskStatus(updated["status"]),
            created_at=updated["created_at"],
            updated_at=updated["updated_at"],
        )
        return InternalTaskStatusChangeResponse(task=task, old_status=old_status)

    async def count_active_tasks(self) -> int:
        await self._ensure_indexes()
        return await self._collection.count_documents({"status": InternalTaskStatus.active.value})

