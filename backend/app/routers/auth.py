import re

from fastapi import APIRouter, HTTPException, status

from app.models.company import Company
from app.models.user import User, UserRole
from app.models.profile import EmployeeProfile
from app.schemas.auth import (
    CompanyRegistration,
    LoginRequest,
    TokenResponse
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def make_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug


@router.post("/register-company", status_code=status.HTTP_201_CREATED)
async def register_company(data: CompanyRegistration):
    email = str(data.email).lower().strip()
    slug = make_slug(data.company_name)

    if not slug:
        raise HTTPException(400, "Invalid company name")

    if await Company.find_one(Company.slug == slug):
        raise HTTPException(409, "Company name is already registered")

    if await User.find_one(User.email == email):
        raise HTTPException(409, "Email is already registered")

    company = Company(name=data.company_name, slug=slug)
    await company.insert()

    user = User(
        full_name=data.full_name,
        email=email,
        hashed_password=hash_password(data.password),
        role=UserRole.HR,
        company_id=str(company.id)
    )
    await user.insert()

    await EmployeeProfile(
        user_id=str(user.id),
        company_id=str(company.id)
    ).insert()

    return {
        "message": "Company registered successfully",
        "company_id": str(company.id),
        "user_id": str(user.id),
        "role": user.role.value
    }


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    email = str(data.email).lower().strip()
    user = await User.find_one(User.email == email)

    if (
        not user
        or not user.is_active
        or not verify_password(data.password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    return {
        "access_token": create_access_token(str(user.id)),
        "token_type": "bearer"
    }