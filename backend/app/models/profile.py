from datetime import datetime, timezone

from beanie import Document, Indexed
from pydantic import Field


class EmployeeProfile(Document):
    user_id: Indexed(str, unique=True)
    company_id: str
    phone: str | None = None
    department: str | None = None
    designation: str | None = None
    employee_code: str | None = None
    manager_user_id: str | None = None
    joining_date: datetime | None = None
    profile_photo: str | None = None
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "employee_profiles"