from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.leave import LeaveType, LeaveApplication

router = APIRouter(
    prefix="/leave-management",
    tags=["Leave Management"]
)


class LeaveTypeInput(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    annual_days: int = Field(ge=1, le=365)


class LeaveInput(BaseModel):
    leave_type: str
    start_date: date
    end_date: date
    reason: str = Field(min_length=3, max_length=500)


def working_days(start, end):
    return sum(
        day.weekday() < 5
        for day in (
            start.fromordinal(n)
            for n in range(start.toordinal(), end.toordinal() + 1)
        )
    )


def is_hr(user):
    return user.role in {UserRole.HR, UserRole.SUPER_ADMIN}


@router.post("/types")
async def create_leave_type(
    data: LeaveTypeInput,
    user: User = Depends(get_current_user)
):
    if not is_hr(user) or not user.company_id:
        raise HTTPException(403, "Permission denied")

    if await LeaveType.find_one(
        LeaveType.company_id == user.company_id,
        LeaveType.name == data.name
    ):
        raise HTTPException(409, "Leave type already exists")

    leave_type = LeaveType(
        company_id=user.company_id,
        **data.model_dump()
    )
    await leave_type.insert()

    return {"message": "Leave type created", "id": str(leave_type.id)}


@router.get("/types")
async def get_leave_types(user: User = Depends(get_current_user)):
    types = await LeaveType.find(
        LeaveType.company_id == user.company_id,
        LeaveType.is_active == True
    ).to_list()

    return types


@router.post("/apply")
async def apply_leave(
    data: LeaveInput,
    user: User = Depends(get_current_user)
):
    if not user.company_id:
        raise HTTPException(403, "Company account required")

    if data.end_date < data.start_date:
        raise HTTPException(400, "Invalid leave dates")

    leave_type = await LeaveType.find_one(
        LeaveType.company_id == user.company_id,
        LeaveType.name == data.leave_type,
        LeaveType.is_active == True
    )

    if not leave_type:
        raise HTTPException(404, "Leave type not found")

    days = working_days(data.start_date, data.end_date)

    if days < 1:
        raise HTTPException(400, "Select at least one working day")

    existing = await LeaveApplication.find(
        LeaveApplication.company_id == user.company_id,
        LeaveApplication.user_id == str(user.id),
        LeaveApplication.status == "approved",
        LeaveApplication.start_date <= data.end_date,
        LeaveApplication.end_date >= data.start_date
    ).first_or_none()

    if existing:
        raise HTTPException(409, "Dates overlap with approved leave")

    application = LeaveApplication(
        company_id=user.company_id,
        user_id=str(user.id),
        total_days=days,
        **data.model_dump()
    )
    await application.insert()

    return {"message": "Leave application submitted"}


@router.get("/my")
async def my_leaves(user: User = Depends(get_current_user)):
    return await LeaveApplication.find(
        LeaveApplication.company_id == user.company_id,
        LeaveApplication.user_id == str(user.id)
    ).sort(-LeaveApplication.created_at).to_list()


@router.get("/company")
async def company_leaves(user: User = Depends(get_current_user)):
    if not is_hr(user):
        raise HTTPException(403, "HR permission required")

    return await LeaveApplication.find(
        LeaveApplication.company_id == user.company_id
    ).sort(-LeaveApplication.created_at).to_list()


@router.get("/balance")
async def leave_balance(user: User = Depends(get_current_user)):
    types = await LeaveType.find(
        LeaveType.company_id == user.company_id,
        LeaveType.is_active == True
    ).to_list()

    year_start = date(date.today().year, 1, 1)
    year_end = date(date.today().year, 12, 31)

    result = []

    for item in types:
        applications = await LeaveApplication.find(
            LeaveApplication.company_id == user.company_id,
            LeaveApplication.user_id == str(user.id),
            LeaveApplication.leave_type == item.name,
            LeaveApplication.status == "approved",
            LeaveApplication.start_date >= year_start,
            LeaveApplication.start_date <= year_end
        ).to_list()

        used = sum(x.total_days for x in applications)

        result.append({
            "leave_type": item.name,
            "allocated": item.annual_days,
            "used": used,
            "remaining": max(0, item.annual_days - used)
        })

    return result


@router.patch("/{application_id}/decision")
async def decide_leave(
    application_id: str,
    decision: str,
    user: User = Depends(get_current_user)
):
    if not is_hr(user):
        raise HTTPException(403, "HR permission required")

    if decision not in {"approved", "rejected"}:
        raise HTTPException(400, "Invalid decision")

    application = await LeaveApplication.get(application_id)

    if (
        not application
        or application.company_id != user.company_id
    ):
        raise HTTPException(404, "Application not found")

    if application.status != "pending":
        raise HTTPException(400, "Application already processed")

    application.status = decision
    application.reviewed_by = str(user.id)
    application.reviewed_at = datetime.now(timezone.utc)

    await application.save()

    return {"message": f"Leave {decision} successfully"}