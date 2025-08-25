from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status

from .models import TaskCreate, TaskRead, TaskStatus, TaskUpdate
from .storage import InMemoryTaskRepository, TaskNotFoundError

app = FastAPI(
    title="Task Manager",
    description="Простое API менеджера задач (CRUD) с FastAPI.",
    version="1.0.0",
    contact={"name": "Task Manager"},
    license_info={"name": "MIT"},
)

repo = InMemoryTaskRepository()


def get_repo() -> InMemoryTaskRepository:
    return repo


@app.get("/health", tags=["meta"], summary="Проверка работоспособности")
def health() -> dict:
    return {"status": "ok"}


@app.post(
    "/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"],
    summary="Создать задачу",
)
def create_task(
    payload: TaskCreate,
    response: Response,
    repository: InMemoryTaskRepository = Depends(get_repo),
) -> TaskRead:
    task = repository.create(payload)
    response.headers["Location"] = f"/tasks/{task.id}"
    return task


@app.get(
    "/tasks/{task_id}",
    response_model=TaskRead,
    tags=["tasks"],
    summary="Получить задачу по ID",
)
def get_task(task_id: UUID, repository: InMemoryTaskRepository = Depends(get_repo)) -> TaskRead:
    try:
        return repository.get(task_id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        ) from None


@app.get(
    "/tasks",
    response_model=list[TaskRead],
    tags=["tasks"],
    summary="Список задач (с фильтрацией и пагинацией)",
)
def list_tasks(
    status_filter: TaskStatus | None = Query(
        default=None,
        alias="status",
        description="Фильтр по статусу: created | in_progress | completed",
    ),
    offset: int = Query(default=0, ge=0, le=10_000, description="Смещение для пагинации"),
    limit: int = Query(default=100, ge=1, le=1_000, description="Размер страницы"),
    repository: InMemoryTaskRepository = Depends(get_repo),
) -> list[TaskRead]:
    return repository.list(status=status_filter, offset=offset, limit=limit)


@app.patch(
    "/tasks/{task_id}",
    response_model=TaskRead,
    tags=["tasks"],
    summary="Обновить задачу (partial update)",
)
def update_task(
    task_id: UUID, payload: TaskUpdate, repository: InMemoryTaskRepository = Depends(get_repo)
) -> TaskRead:
    try:
        return repository.update(task_id, payload)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        ) from None


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["tasks"],
    summary="Удалить задачу",
)
def delete_task(task_id: UUID, repository: InMemoryTaskRepository = Depends(get_repo)) -> Response:
    try:
        repository.delete(task_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        ) from None
