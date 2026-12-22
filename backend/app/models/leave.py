from datetime import date, datetime, timezone
from enum import Enum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field


class LeaveStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class LeaveRequest(Document):
    company_id: Indexed(PydanticObjectId)
    user_id: Indexed(PydanticObjectId)
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus = LeaveStatus.PENDING
    decided_by: PydanticObjectId | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "leave_requests"



class LeaveType(Document):
    company_id: str
    name: str
    annual_days: int = 12
    is_active: bool = True

    class Settings:
        name = "leave_types"


class LeaveApplication(Document):
    company_id: str
    user_id: str
    leave_type: str
    start_date: date
    end_date: date
    total_days: int
    reason: str
    status: str = "pending"
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "leave_applications"