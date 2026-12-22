from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from app.database import connect_db, close_db
from app.routers import auth, profiles, employees, attendance_records, leave_management, project_management, payroll, dashboard, reports


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="PeopleOS HRMS API",
    description="Multi-Tenant SaaS Human Resource Management System",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(profiles.router)
app.include_router(attendance_records.router)
app.include_router(leave_management.router)
app.include_router(project_management.router)
app.include_router(payroll.router)
app.include_router(dashboard.router)
app.include_router(reports.router)


@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "healthy", "database": "connected"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)