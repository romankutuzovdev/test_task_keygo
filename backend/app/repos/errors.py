class RepoError(Exception):
    """Base class for repository errors."""


class DuplicateInternalTaskError(RepoError):
    def __init__(self, booking_id: str, existing_task_id: str):
        super().__init__("Internal task already exists")
        self.booking_id = booking_id
        self.existing_task_id = existing_task_id


class InternalTaskNotFoundError(RepoError):
    def __init__(self, task_id: str):
        super().__init__("Internal task not found")
        self.task_id = task_id

