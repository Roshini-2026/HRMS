from datetime import datetime, timezone
from enum import Enum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class EmploymentStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"


class Employee(Document):
    company_id: Indexed(PydanticObjectId)
    user_id: PydanticObjectId | None = None
    employee_code: str
    name: str
    email: str
    salary: float | None = None
    currency: str = "INR"
    department: str | None = None
    designation: str | None = None
    manager_id: PydanticObjectId | None = None
    status: EmploymentStatus = EmploymentStatus.ACTIVE
    joined_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "employees"
        indexes = [IndexModel([("company_id", ASCENDING), ("employee_code", ASCENDING)], unique=True)]
