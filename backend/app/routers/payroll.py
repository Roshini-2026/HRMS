from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.employee import Employee
from app.models.payroll import SalaryStructure, PayrollRecord
from app.schemas.payroll import SalaryInput, PayrollInput

router = APIRouter(prefix="/payroll", tags=["Payroll"])


def payroll_access(user):
    return user.role in {
        UserRole.HR,
        UserRole.PAYROLL_ADMIN,
    }


@router.post("/salary")
async def create_salary(
    data: SalaryInput,
    user: User = Depends(get_current_user)
):
    if not payroll_access(user):
        raise HTTPException(403, "Payroll permission required")

    employee = await Employee.get(data.employee_id)

    if not employee or employee.company_id != user.company_id:
        raise HTTPException(404, "Employee not found")

    existing = await SalaryStructure.find_one(
        SalaryStructure.company_id == user.company_id,
        SalaryStructure.employee_id == data.employee_id,
        SalaryStructure.is_active == True
    )

    if existing:
        existing.is_active = False
        await existing.save()

    salary = SalaryStructure(
        company_id=user.company_id,
        **data.model_dump()
    )
    await salary.insert()

    return {"message": "Salary structure saved"}


@router.get("/salary")
async def list_salaries(
    user: User = Depends(get_current_user)
):
    if not payroll_access(user):
        raise HTTPException(403, "Payroll permission required")

    return await SalaryStructure.find(
        SalaryStructure.company_id == user.company_id,
        SalaryStructure.is_active == True
    ).to_list()


@router.post("/generate")
async def generate_payroll(
    data: PayrollInput,
    user: User = Depends(get_current_user)
):
    if not payroll_access(user):
        raise HTTPException(403, "Payroll permission required")

    salaries = await SalaryStructure.find(
        SalaryStructure.company_id == user.company_id,
        SalaryStructure.is_active == True
    ).to_list()

    generated = 0

    for salary in salaries:
        existing = await PayrollRecord.find_one(
            PayrollRecord.company_id == user.company_id,
            PayrollRecord.employee_id == salary.employee_id,
            PayrollRecord.month == data.month,
            PayrollRecord.year == data.year
        )

        if existing:
            continue

        allowances = sum(salary.allowances.values())
        deductions = sum(salary.deductions.values())

        record = PayrollRecord(
            company_id=user.company_id,
            employee_id=salary.employee_id,
            month=data.month,
            year=data.year,
            basic_salary=salary.basic_salary,
            allowances=allowances,
            deductions=deductions,
            net_salary=salary.basic_salary + allowances - deductions
        )

        await record.insert()
        generated += 1

    return {"message": "Payroll generated", "records": generated}


@router.get("/records")
async def payroll_records(
    user: User = Depends(get_current_user)
):
    if not payroll_access(user):
        raise HTTPException(403, "Payroll permission required")

    return await PayrollRecord.find(
        PayrollRecord.company_id == user.company_id
    ).sort(-PayrollRecord.year, -PayrollRecord.month).to_list()


@router.patch("/{record_id}/approve")
async def approve_payroll(
    record_id: str,
    user: User = Depends(get_current_user)
):
    if user.role != UserRole.PAYROLL_ADMIN:
        raise HTTPException(403, "Payroll Admin permission required")

    record = await PayrollRecord.get(record_id)

    if not record or record.company_id != user.company_id:
        raise HTTPException(404, "Payroll record not found")

    if record.status != "draft":
        raise HTTPException(400, "Only draft payroll can be approved")

    record.status = "approved"
    record.approved_by = str(user.id)
    await record.save()

    return {"message": "Payroll approved"}


@router.patch("/{record_id}/pay")
async def mark_paid(
    record_id: str,
    user: User = Depends(get_current_user)
):
    if user.role != UserRole.PAYROLL_ADMIN:
        raise HTTPException(403, "Payroll Admin permission required")

    record = await PayrollRecord.get(record_id)

    if not record or record.company_id != user.company_id:
        raise HTTPException(404, "Payroll record not found")

    if record.status != "approved":
        raise HTTPException(400, "Approve payroll before marking paid")

    record.status = "paid"
    record.paid_at = datetime.now(timezone.utc)
    await record.save()

    return {"message": "Payroll marked as paid"}


@router.get("/my-payslips")
async def my_payslips(
    user: User = Depends(get_current_user)
):
    return await PayrollRecord.find(
        PayrollRecord.company_id == user.company_id,
        PayrollRecord.employee_id == str(user.id)
    ).to_list()