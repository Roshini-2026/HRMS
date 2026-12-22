from datetime import date, datetime, timezone
from enum import Enum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field


class WorkStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"


class Project(Document):
    company_id: Indexed(PydanticObjectId)
    name: str
    description: str = ""
    start_date: date | None = None
    end_date: date | None = None
    manager_id: PydanticObjectId
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "projects"


class Task(Document):
    company_id: Indexed(PydanticObjectId)
    project_id: PydanticObjectId
    title: str
    description: str = ""
    assignee_id: PydanticObjectId
    created_by: PydanticObjectId
    status: WorkStatus = WorkStatus.TODO
    due_date: date | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "tasks"



class ProjectRecord(Document):
    company_id: str
    name: str
    description: str = ""
    manager_id: str
    member_ids: list[str] = []
    start_date: date
    end_date: date | None = None
    status: str = "active"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "project_records"


class TaskRecord(Document):
    company_id: str
    project_id: str
    title: str
    description: str = ""
    assigned_to: str
    priority: str = "medium"
    status: str = "todo"
    due_date: date | None = None
    created_by: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "task_records"
