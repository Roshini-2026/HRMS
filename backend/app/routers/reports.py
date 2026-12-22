import io

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.leave import LeaveApplication
from app.models.payroll import PayrollRecord

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/employees")
async def employee_report(
    user: User = Depends(get_current_user)
):
    if user.role not in {UserRole.HR, UserRole.SUPER_ADMIN}:
        raise HTTPException(403, "HR permission required")

    return await Employee.find(
        Employee.company_id == user.company_id
    ).to_list()


@router.get("/attendance")
async def attendance_report(
    user: User = Depends(get_current_user)
):
    if user.role not in {UserRole.HR, UserRole.SUPER_ADMIN}:
        raise HTTPException(403, "HR permission required")

    records = await AttendanceRecord.find(
        AttendanceRecord.company_id == user.company_id
    ).to_list()

    return [
        {
            "employee_id": x.user_id,
            "date": x.work_date,
            "check_in": x.check_in,
            "check_out": x.check_out,
            "worked_minutes": x.worked_minutes
        }
        for x in records
    ]


@router.get("/leave")
async def leave_report(
    user: User = Depends(get_current_user)
):
    if user.role not in {UserRole.HR, UserRole.SUPER_ADMIN}:
        raise HTTPException(403, "HR permission required")

    return await LeaveApplication.find(
        LeaveApplication.company_id == user.company_id
    ).to_list()


@router.get("/payroll")
async def payroll_report(
    user: User = Depends(get_current_user)
):
    if user.role != UserRole.PAYROLL_ADMIN:
        raise HTTPException(403, "Payroll permission required")

    return await PayrollRecord.find(
        PayrollRecord.company_id == user.company_id
    ).to_list()


@router.get("/attendance/export")
async def export_attendance(
    user: User = Depends(get_current_user)
):
    if user.role not in {UserRole.HR, UserRole.SUPER_ADMIN}:
        raise HTTPException(403, "HR permission required")

    records = await AttendanceRecord.find(
        AttendanceRecord.company_id == user.company_id
    ).to_list()

    df = pd.DataFrame([
        {
            "Employee ID": x.user_id,
            "Date": str(x.work_date),
            "Check In": str(x.check_in or ""),
            "Check Out": str(x.check_out or ""),
            "Worked Minutes": x.worked_minutes
        }
        for x in records
    ])

    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=attendance.csv"
        }
    )