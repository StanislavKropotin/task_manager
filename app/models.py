from enum import Enum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    created = "created"
    in_progress = "in_progress"
    completed = "completed"


Title = Annotated[str, Field(min_length=1, max_length=200, description="Task title")]


class TaskBase(BaseModel):
    title: Title
    description: str | None = Field(default=None, max_length=1000)
    status: TaskStatus = TaskStatus.created


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Title | None = None
    description: str | None = Field(default=None, max_length=1000)
    status: TaskStatus | None = None


class TaskRead(TaskBase):
    id: UUID

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "8f0b66f7-5d3b-4a27-8cda-1e3bb2fd0c3a",
                "title": "Write tests",
                "description": "Cover CRUD endpoints",
                "status": "in_progress",
            }
        }
    }
