from datetime import datetime

from pydantic import BaseModel


class ProfileResponse(BaseModel):
    user_id: str
    full_name: str
    email: str
    role: str
    company_id: str | None
    phone: str | None
    department: str | None
    designation: str | None
    employee_code: str | None
    manager_user_id: str | None
    joining_date: datetime | None
    profile_photo: str | None