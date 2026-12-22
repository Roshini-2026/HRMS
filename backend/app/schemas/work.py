from datetime import date
from beanie import PydanticObjectId
from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=2000)
    start_date: date | None = None
    end_date: date | None = None


class TaskCreate(BaseModel):
    project_id: PydanticObjectId
    title: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=3000)
    assignee_id: PydanticObjectId
    due_date: date | None = None
