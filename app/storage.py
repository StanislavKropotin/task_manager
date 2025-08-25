from __future__ import annotations

from threading import Lock
from uuid import UUID, uuid4

from .models import TaskCreate, TaskRead, TaskStatus, TaskUpdate


class TaskNotFoundError(KeyError):
    pass


class InMemoryTaskRepository:
    """
    Потокобезопасное in-memory хранилище задач.
    """

    def __init__(self) -> None:
        self._tasks: dict[UUID, TaskRead] = {}
        self._lock = Lock()

    def create(self, payload: TaskCreate) -> TaskRead:
        with self._lock:
            task_id = uuid4()
            task = TaskRead(id=task_id, **payload.model_dump())
            self._tasks[task_id] = task
            return task

    def get(self, task_id: UUID) -> TaskRead:
        with self._lock:
            try:
                return self._tasks[task_id]
            except KeyError as exc:
                raise TaskNotFoundError(str(task_id)) from exc

    def list(
        self,
        *,
        status: TaskStatus | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[TaskRead]:
        with self._lock:
            items = list(self._tasks.values())
            if status is not None:
                items = [t for t in items if t.status == status]
            return items[offset : offset + limit]

    def update(self, task_id: UUID, payload: TaskUpdate) -> TaskRead:
        with self._lock:
            if task_id not in self._tasks:
                raise TaskNotFoundError(str(task_id))
            current = self._tasks[task_id]
            updated = current.model_copy(update=payload.model_dump(exclude_unset=True))
            self._tasks[task_id] = updated
            return updated

    def delete(self, task_id: UUID) -> None:
        with self._lock:
            if task_id not in self._tasks:
                raise TaskNotFoundError(str(task_id))
            del self._tasks[task_id]
