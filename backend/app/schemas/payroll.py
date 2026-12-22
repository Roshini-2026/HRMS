from pydantic import BaseModel, Field


class SalaryInput(BaseModel):
    employee_id: str
    basic_salary: float = Field(gt=0)
    allowances: dict[str, float] = Field(default_factory=dict)
    deductions: dict[str, float] = Field(default_factory=dict)


class PayrollInput(BaseModel):
    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2020, le=2100)