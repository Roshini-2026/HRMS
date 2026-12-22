from datetime import datetime, timezone

from beanie import Document
from pydantic import Field


class SalaryStructure(Document):
    company_id: str
    employee_id: str
    basic_salary: float
    allowances: dict[str, float] = Field(default_factory=dict)
    deductions: dict[str, float] = Field(default_factory=dict)
    currency: str = "INR"
    is_active: bool = True

    class Settings:
        name = "salary_structures"


class PayrollRecord(Document):
    company_id: str
    employee_id: str
    month: int
    year: int
    basic_salary: float
    allowances: float = 0
    deductions: float = 0
    net_salary: float
    status: str = "draft"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    approved_by: str | None = None
    paid_at: datetime | None = None

    class Settings:
        name = "payroll_records"