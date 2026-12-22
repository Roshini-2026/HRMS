from beanie import init_beanie
from pymongo import AsyncMongoClient

from app.core.config import settings
from app.models.attendance import Attendance, AttendanceRecord
from app.models.company import Company
from app.models.employee import Employee
from app.models.leave import LeaveRequest, LeaveType, LeaveApplication
from app.models.user import User
from app.models.payroll import SalaryStructure, PayrollRecord
from app.models.work import Project, Task, ProjectRecord, TaskRecord
from app.models.profile import EmployeeProfile

client = AsyncMongoClient(
    settings.mongodb_url,
    serverSelectionTimeoutMS=5000,
)


async def connect_db():
    await client.admin.command("ping")
    await init_beanie(
        database=client[settings.database_name],
        document_models=[
            Company,
            User,
            Employee,
            Attendance,
            AttendanceRecord,
            LeaveRequest,
            LeaveType,
            LeaveApplication,
            Project,
            Task,
            ProjectRecord,
            SalaryStructure,
            PayrollRecord,
            TaskRecord,
            EmployeeProfile,
        ],
    )


async def close_db():
    await client.close()
