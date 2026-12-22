from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.models.attendance import AttendanceRecord
from app.models.user import User, UserRole

router = APIRouter(
    prefix="/attendance-records",
    tags=["Attendance"]
)


@router.post("/check-in")
async def check_in(user: User = Depends(get_current_user)):
    if not user.company_id:
        raise HTTPException(403, "Company account required")

    now = datetime.now(timezone.utc)
    today = now.date()

    record = await AttendanceRecord.find_one(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.user_id == str(user.id),
        AttendanceRecord.work_date == today
    )

    if record:
        raise HTTPException(400, "Attendance already marked today")

    record = AttendanceRecord(
        company_id=user.company_id,
        user_id=str(user.id),
        work_date=today,
        check_in=now
    )

    await record.insert()

    return {"message": "Check-in successful", "check_in": now}


@router.post("/check-out")
async def check_out(user: User = Depends(get_current_user)):
    today = datetime.now(timezone.utc).date()

    record = await AttendanceRecord.find_one(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.user_id == str(user.id),
        AttendanceRecord.work_date == today
    )

    if not record or not record.check_in:
        raise HTTPException(400, "Please check in first")

    if record.check_out:
        raise HTTPException(400, "Already checked out")

    now = datetime.now(timezone.utc)

    record.check_out = now
    record.worked_minutes = max(
        0,
        int((now - record.check_in).total_seconds() // 60)
    )

    await record.save()

    return {
        "message": "Check-out successful",
        "worked_minutes": record.worked_minutes
    }


@router.get("/my-history")
async def my_attendance(user: User = Depends(get_current_user)):
    records = await AttendanceRecord.find(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.user_id == str(user.id)
    ).sort(-AttendanceRecord.work_date).to_list()

    return [
        {
            "id": str(record.id),
            "work_date": record.work_date,
            "check_in": record.check_in,
            "check_out": record.check_out,
            "worked_minutes": record.worked_minutes,
            "status": record.status
        }
        for record in records
    ]


@router.get("/company")
async def company_attendance(
    user: User = Depends(get_current_user)
):
    if user.role not in {UserRole.HR, UserRole.SUPER_ADMIN}:
        raise HTTPException(403, "Permission denied")

    if not user.company_id:
        raise HTTPException(403, "Company account required")

    records = await AttendanceRecord.find(
        AttendanceRecord.company_id == user.company_id
    ).sort(-AttendanceRecord.work_date).to_list()

    return [
        {
            "id": str(record.id),
            "user_id": record.user_id,
            "work_date": record.work_date,
            "check_in": record.check_in,
            "check_out": record.check_out,
            "worked_minutes": record.worked_minutes,
            "status": record.status
        }
        for record in records
    ]