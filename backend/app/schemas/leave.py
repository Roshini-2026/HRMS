from datetime import date
from pydantic import BaseModel, Field, model_validator


class LeaveCreate(BaseModel):
    leave_type: str = Field(min_length=2, max_length=40)
    start_date: date
    end_date: date
    reason: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be before start_date")
        return self


class LeaveDecision(BaseModel):
    status: str
