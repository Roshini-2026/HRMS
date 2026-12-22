
from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError

from app.core.dependencies import get_current_user, require_roles
from app.models.company import Company
from app.models.employee import Employee
from app.models.user import User, UserRole
from app.schemas.employee import EmployeeCreate

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("", status_code=201)
async def create_employee(
    data: EmployeeCreate,
    user: User = Depends(require_roles(UserRole.HR)),
):
    if not user.company_id:
        raise HTTPException(
            status_code=400,
            detail="A company-scoped HR account is required",
        )

    company = await Company.get(user.company_id)

    if not company or not company.is_active:
        raise HTTPException(status_code=403, detail="Company is inactive")

    employee = Employee(
        company_id=user.company_id,
        employee_code=data.employee_code.strip(),
        name=data.name.strip(),
        email=str(data.email).lower(),
        department=data.department,
        designation=data.designation,
    )

    try:
        await employee.insert()
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Employee code already exists",
        )

    return {
        "id": str(employee.id),
        "name": employee.name,
        "employee_code": employee.employee_code,
    }


@router.get("")
async def list_employees(
    user: User = Depends(get_current_user),
):
    if user.role == UserRole.SUPER_ADMIN or not user.company_id:
        raise HTTPException(
            status_code=400,
            detail="Company scope required",
        )

    employees = await Employee.find(
        Employee.company_id == user.company_id
    ).to_list()

    return [
        {
            "id": str(e.id),
            "employee_code": e.employee_code,
            "name": e.name,
            "email": e.email,
            "department": e.department,
            "designation": e.designation,
            "status": e.status.value,
        }
        for e in employees
    ]
