from pydantic import BaseModel, Field, EmailStr


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department: str | None = None
    designation: str | None = None
