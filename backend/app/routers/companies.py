from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError

from app.core.dependencies import require_roles, require_company_user
from app.models.company import Company, CompanyStatus
from app.models.user import User, UserRole
from app.schemas.company import CompanyCreate

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.post("", status_code=201)
async def create_company(
    data: CompanyCreate,
    _: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
):
    company = Company(name=data.name.strip(), slug=data.slug)
    try:
        await company.insert()
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Company slug already exists")
    return {"id": str(company.id), "name": company.name, "slug": company.slug}


@router.get("/me")
async def get_my_company(user: User = Depends(require_company_user)):
    company = await Company.get(user.company_id)
    if not company or company.status != CompanyStatus.ACTIVE:
        raise HTTPException(status_code=403, detail="Company is inactive or unavailable")
    return {
        "id": str(company.id),
        "name": company.name,
        "slug": company.slug,
        "status": company.status.value,
    }
