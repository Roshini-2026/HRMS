from datetime import datetime, timezone
from enum import Enum

from beanie import Document, Indexed
from pydantic import Field


class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    HR = "hr"
    PAYROLL_ADMIN = "payroll_admin"
    MANAGER = "manager"
    TEAM_LEAD = "team_lead"
    EMPLOYEE = "employee"


class User(Document):
    full_name: str
    email: Indexed(str, unique=True)
    hashed_password: str
    role: UserRole
    company_id: str | None = None
    is_active: bool = True
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "users"