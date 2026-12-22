from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import require_company_user
from app.models.attendance import Attendance
from app.models.user import User

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/check-in", status_code=201)
async def check_in(user: User = Depends(require_company_user)):
    now = datetime.now(timezone.utc)
    existing = await Attendance.find_one(
        Attendance.company_id == user.company_id,
        Attendance.user_id == user.id,
        Attendance.check_out == None,
    )
    if existing:
        raise HTTPException(status_code=409, detail="You already have an open attendance session")
    record = Attendance(company_id=user.company_id, user_id=user.id, check_in=now)
    await record.insert()
    return {"id": str(record.id), "check_in": now}


@router.post("/check-out")
async def check_out(user: User = Depends(require_company_user)):
    record = await Attendance.find_one(
        Attendance.company_id == user.company_id,
        Attendance.user_id == user.id,
        Attendance.check_out == None,
    )
    if not record:
        raise HTTPException(status_code=404, detail="No open attendance session found")
    record.check_out = datetime.now(timezone.utc)
    await record.save()
    return {"id": str(record.id), "check_in": record.check_in, "check_out": record.check_out}


@router.get("/me")
async def my_attendance(user: User = Depends(require_company_user)):
    records = await Attendance.find(
        Attendance.company_id == user.company_id,
        Attendance.user_id == user.id,
    ).sort("-check_in").limit(100).to_list()
    return [
        {"id": str(r.id), "check_in": r.check_in, "check_out": r.check_out}
        for r in records
    ]
