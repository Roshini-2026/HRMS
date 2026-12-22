from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import require_company_user, require_roles
from app.models.employee import Employee
from app.models.user import User, UserRole
from app.models.work import Project, Task
from app.schemas.work import ProjectCreate, TaskCreate

router = APIRouter(tags=["Projects and Tasks"])


@router.post("/projects", status_code=201)
async def create_project(
    data: ProjectCreate,
    user: User = Depends(require_roles(UserRole.MANAGER)),
):
    if user.company_id is None:
        raise HTTPException(status_code=400, detail="Company scope required")
    project = Project(
        company_id=user.company_id,
        name=data.name,
        description=data.description,
        start_date=data.start_date,
        end_date=data.end_date,
        manager_id=user.id,
    )
    await project.insert()
    return {"id": str(project.id), "name": project.name}


@router.get("/projects")
async def list_projects(user: User = Depends(require_company_user)):
    projects = await Project.find(Project.company_id == user.company_id).to_list()
    return [{"id": str(p.id), "name": p.name, "description": p.description} for p in projects]


@router.post("/tasks", status_code=201)
async def create_task(
    data: TaskCreate,
    user: User = Depends(require_roles(UserRole.MANAGER, UserRole.TEAM_LEAD)),
):
    if user.company_id is None:
        raise HTTPException(status_code=400, detail="Company scope required")
    project = await Project.get(data.project_id)
    if not project or project.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="Project not found")
    assignee = await Employee.find_one(
        Employee.company_id == user.company_id,
        Employee.user_id == data.assignee_id,
    )
    if not assignee:
        raise HTTPException(status_code=404, detail="Assignee not found in this company")
    task = Task(
        company_id=user.company_id,
        project_id=data.project_id,
        title=data.title,
        description=data.description,
        assignee_id=data.assignee_id,
        created_by=user.id,
        due_date=data.due_date,
    )
    await task.insert()
    return {"id": str(task.id), "title": task.title}


@router.get("/tasks")
async def list_tasks(user: User = Depends(require_company_user)):
    query = {"company_id": user.company_id}
    if user.role == UserRole.EMPLOYEE:
        query["assignee_id"] = user.id
    tasks = await Task.find(query).limit(500).to_list()
    return [
        {
            "id": str(t.id),
            "project_id": str(t.project_id),
            "title": t.title,
            "description": t.description,
            "assignee_id": str(t.assignee_id),
            "status": t.status.value,
            "due_date": t.due_date,
        }
        for t in tasks
    ]
