from datetime import date, datetime, timezone

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field
from pymongo import ASCENDING, IndexModel


class Attendance(Document):
    company_id: Indexed(PydanticObjectId)
    user_id: Indexed(PydanticObjectId)
    check_in: datetime | None = None
    check_out: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "attendance"
        indexes = [[("company_id", 1), ("user_id", 1), ("check_in", -1)]]


class AttendanceRecord(Document):
    company_id: str
    user_id: str
    work_date: date = Field(
        default_factory=lambda: datetime.now(timezone.utc).date()
    )
    check_in: datetime | None = None
    check_out: datetime | None = None
    worked_minutes: int = 0
    status: str = "present"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "attendance_records"
        indexes = [
            IndexModel(
                [("company_id", ASCENDING),
                 ("user_id", ASCENDING),
                 ("work_date", ASCENDING)],
                unique=True
            )
        ]