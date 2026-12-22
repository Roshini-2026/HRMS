from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.leave import LeaveApplication
from app.models.work import ProjectRecord, TaskRecord
from app.models.payroll import PayrollRecord

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview")
async def dashboard(
    user: User = Depends(get_current_user)
):
    company_id = user.company_id

    if not company_id:
        raise HTTPException(403, "Company account required")

    if user.role == UserRole.EMPLOYEE:
        return {
            "role": "employee",
            "my_tasks": await TaskRecord.find(
                TaskRecord.company_id == company_id,
                TaskRecord.assigned_to == str(user.id)
            ).count(),
            "my_leaves": await LeaveApplication.find(
                LeaveApplication.company_id == company_id,
                LeaveApplication.user_id == str(user.id)
            ).count()
        }

    if user.role in {UserRole.MANAGER, UserRole.TEAM_LEAD}:
        return {
            "role": user.role.value,
            "my_projects": await ProjectRecord.find(
                ProjectRecord.company_id == company_id,
                ProjectRecord.manager_id == str(user.id)
            ).count(),
            "my_tasks": await TaskRecord.find(
                TaskRecord.company_id == company_id,
                TaskRecord.assigned_to == str(user.id)
            ).count()
        }

    if user.role == UserRole.PAYROLL_ADMIN:
        return {
            "role": "payroll_admin",
            "payroll_records": await PayrollRecord.find(
                PayrollRecord.company_id == company_id
            ).count()
        }

    if user.role == UserRole.HR:
        return {
            "role": "hr",
            "employees": await Employee.find(
                Employee.company_id == company_id
            ).count(),
            "pending_leaves": await LeaveApplication.find(
                LeaveApplication.company_id == company_id,
                LeaveApplication.status == "pending"
            ).count(),
            "attendance_records": await AttendanceRecord.find(
                AttendanceRecord.company_id == company_id
            ).count(),
            "projects": await ProjectRecord.find(
                ProjectRecord.company_id == company_id
            ).count()
        }

    if user.role == UserRole.SUPER_ADMIN:
        return {
            "role": "super_admin",
            "message": "Platform overview"
        }

    raise HTTPException(403, "Dashboard permission denied")