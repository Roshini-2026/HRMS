from datetime import datetime

from pydantic import BaseModel


class AttendanceResponse(BaseModel):
    id: str
    user_id: str
    work_date: str
    check_in: datetime | None
    check_out: datetime | None
    worked_minutes: int
    status: str