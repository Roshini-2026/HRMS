from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.work import ProjectRecord, TaskRecord

router = APIRouter(
    prefix="/project-management",
    tags=["Projects and Tasks"]
)


class ProjectInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = ""
    member_ids: list[str] = []
    start_date: date
    end_date: date | None = None


class TaskInput(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    description: str = ""
    assigned_to: str
    priority: str = "medium"
    due_date: date | None = None


@router.post("/projects")
async def create_project(
    data: ProjectInput,
    user: User = Depends(get_current_user)
):
    if user.role not in {
        UserRole.HR, UserRole.MANAGER, UserRole.SUPER_ADMIN
    }:
        raise HTTPException(403, "Permission denied")

    if not user.company_id:
        raise HTTPException(403, "Company account required")

    if data.end_date and data.end_date < data.start_date:
        raise HTTPException(400, "Invalid project dates")

    for member_id in set(data.member_ids + [str(user.id)]):
        member = await User.get(member_id)
        if not member or member.company_id != user.company_id or not member.is_active:
            raise HTTPException(400, "Invalid project member")

    project = ProjectRecord(
        company_id=user.company_id,
        manager_id=str(user.id),
        **data.model_dump()
    )

    await project.insert()

    return {"message": "Project created", "id": str(project.id)}


@router.get("/projects")
async def list_projects(user: User = Depends(get_current_user)):
    if not user.company_id:
        raise HTTPException(403, "Company account required")

    if user.role in {UserRole.HR, UserRole.SUPER_ADMIN}:
        query = ProjectRecord.company_id == user.company_id
    else:
        query = {
            "$and": [
                {"company_id": user.company_id},
                {"$or": [
                    {"manager_id": str(user.id)},
                    {"member_ids": str(user.id)}
                ]}
            ]
        }

    return await ProjectRecord.find(query).to_list()


@router.post("/projects/{project_id}/tasks")
async def create_task(
    project_id: str,
    data: TaskInput,
    user: User = Depends(get_current_user)
):
    project = await ProjectRecord.get(project_id)

    if (
        not project
        or project.company_id != user.company_id
    ):
        raise HTTPException(404, "Project not found")

    if user.role not in {
        UserRole.HR, UserRole.MANAGER, UserRole.TEAM_LEAD
    }:
        raise HTTPException(403, "Permission denied")

    if (
        project.manager_id != str(user.id)
        and str(user.id) not in project.member_ids
        and user.role != UserRole.HR
    ):
        raise HTTPException(403, "Project access denied")

    if data.priority not in {"low", "medium", "high", "urgent"}:
        raise HTTPException(400, "Invalid task priority")

    if data.assigned_to not in project.member_ids:
        raise HTTPException(400, "Assignee is not a project member")

    assignee = await User.get(data.assigned_to)

    if not assignee or not assignee.is_active or assignee.company_id != user.company_id:
        raise HTTPException(400, "Invalid task assignee")

    task = TaskRecord(
        company_id=user.company_id,
        project_id=project_id,
        created_by=str(user.id),
        **data.model_dump()
    )

    await task.insert()

    return {"message": "Task created", "id": str(task.id)}


@router.get("/tasks")
async def list_tasks(user: User = Depends(get_current_user)):
    if user.role in {UserRole.HR, UserRole.SUPER_ADMIN}:
        query = TaskRecord.company_id == user.company_id
    else:
        query = {
            "$and": [
                {"company_id": user.company_id},
                {"assigned_to": str(user.id)}
            ]
        }

    return await TaskRecord.find(query).to_list()


@router.patch("/tasks/{task_id}/status")
async def update_task_status(
    task_id: str,
    status: str,
    user: User = Depends(get_current_user)
):
    if status not in {"todo", "in_progress", "completed", "blocked"}:
        raise HTTPException(400, "Invalid task status")

    task = await TaskRecord.get(task_id)

    if not task or task.company_id != user.company_id:
        raise HTTPException(404, "Task not found")

    allowed = (
        task.assigned_to == str(user.id)
        or user.role in {UserRole.HR, UserRole.MANAGER, UserRole.TEAM_LEAD}
    )

    if not allowed:
        raise HTTPException(403, "Permission denied")

    task.status = status
    await task.save()

    return {"message": "Task status updated"}