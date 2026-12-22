from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.profile import EmployeeProfile
from app.schemas.profile import ProfileResponse

router = APIRouter(prefix="/profiles", tags=["Profiles"])


async def build_profile(user: User):
    profile = await EmployeeProfile.find_one(
        EmployeeProfile.user_id == str(user.id),
        EmployeeProfile.company_id == user.company_id
    )

    if not profile:
        raise HTTPException(404, "Profile not found")

    return {
        "user_id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role.value,
        "company_id": user.company_id,
        "phone": profile.phone,
        "department": profile.department,
        "designation": profile.designation,
        "employee_code": profile.employee_code,
        "manager_user_id": profile.manager_user_id,
        "joining_date": profile.joining_date,
        "profile_photo": profile.profile_photo
    }


@router.get("/me", response_model=ProfileResponse)
async def my_profile(user: User = Depends(get_current_user)):
    return await build_profile(user)


@router.get("/{user_id}", response_model=ProfileResponse)
async def view_profile(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    target = await User.get(user_id)

    if not target or not target.is_active:
        raise HTTPException(404, "User not found")

    # Never allow a company user to access another company's profile.
    if target.company_id != current_user.company_id:
        raise HTTPException(404, "User not found")

    allowed = (
        target.id == current_user.id
        or current_user.role == UserRole.HR
    )

    if current_user.role in {UserRole.MANAGER, UserRole.TEAM_LEAD}:
        target_profile = await EmployeeProfile.find_one(
            EmployeeProfile.user_id == str(target.id),
            EmployeeProfile.company_id == current_user.company_id
        )
        allowed = allowed or (
            target_profile is not None
            and target_profile.manager_user_id == str(current_user.id)
        )

    if not allowed:
        raise HTTPException(403, "You do not have permission to view this profile")

    return await build_profile(target)