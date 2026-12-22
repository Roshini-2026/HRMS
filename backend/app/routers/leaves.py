from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import require_company_user, require_roles
from app.models.leave import LeaveRequest, LeaveStatus
from app.models.user import User, UserRole
from app.schemas.leave import LeaveCreate, LeaveDecision

router = APIRouter(prefix="/leaves", tags=["Leave"])


@router.post("", status_code=201)
async def create_leave(data: LeaveCreate, user: User = Depends(require_company_user)):
    leave = LeaveRequest(
        company_id=user.company_id,
        user_id=user.id,
        leave_type=data.leave_type,
        start_date=data.start_date,
        end_date=data.end_date,
        reason=data.reason,
    )
    await leave.insert()
    return {"id": str(leave.id), "status": leave.status.value}


@router.get("")
async def list_leaves(user: User = Depends(require_company_user)):
    query = {"company_id": user.company_id}
    if user.role == UserRole.EMPLOYEE:
        query["user_id"] = user.id
    records = await LeaveRequest.find(query).sort("-created_at").limit(200).to_list()
    return [
        {
            "id": str(item.id),
            "user_id": str(item.user_id),
            "leave_type": item.leave_type,
            "start_date": item.start_date,
            "end_date": item.end_date,
            "reason": item.reason,
            "status": item.status.value,
        }
        for item in records
    ]


@router.patch("/{leave_id}/decision")
async def decide_leave(
    leave_id: str,
    data: LeaveDecision,
    user: User = Depends(require_roles(UserRole.HR, UserRole.MANAGER, UserRole.TEAM_LEAD)),
):
    if user.company_id is None:
        raise HTTPException(status_code=400, detail="Company scope required")
    if data.status not in {LeaveStatus.APPROVED.value, LeaveStatus.REJECTED.value}:
        raise HTTPException(status_code=422, detail="Decision must be approved or rejected")
    try:
        record = await LeaveRequest.get(leave_id)
    except (ValueError, TypeError):
        record = None
    if not record or record.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="Leave request not found")
    if record.status != LeaveStatus.PENDING:
        raise HTTPException(status_code=409, detail="Leave request already decided")
    record.status = LeaveStatus(data.status)
    record.decided_by = user.id
    await record.save()
    return {"id": str(record.id), "status": record.status.value}
