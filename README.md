# HRMS Backend Starter

A multi-tenant HRMS backend foundation built with FastAPI, MongoDB, Beanie, JWT and bcrypt.

## Requirements
- Python 3.12
- MongoDB running locally or MongoDB Atlas

## Windows CMD setup
```cmd
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Edit `.env` and set a long random `JWT_SECRET`, plus a strong bootstrap admin password.

Run:
```cmd
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000/docs`.

## First Super Admin
On startup, the app creates the configured Super Admin if that email does not already exist.
Keep bootstrap credentials private and change/remove the bootstrap password after initial setup.
The bootstrap account is platform-wide and has no company_id.

## Main endpoints
- `GET /health`
- `POST /auth/login`
- `GET /auth/me`
- `POST /companies` (Super Admin)
- `GET /companies/me` (company users)
- `POST /employees` (HR / Super Admin)
- `GET /employees` (company users; tenant scoped)
- `POST /attendance/check-in` (authenticated user)
- `POST /attendance/check-out` (authenticated user)
- `GET /attendance/me` (authenticated user)
- `POST /leaves` (authenticated user)
- `GET /leaves` (company scoped; HR/Manager/Team Lead can see company requests)
- `PATCH /leaves/{leave_id}/decision` (HR / Manager / Team Lead)
- `POST /projects` (Manager / Super Admin)
- `GET /projects` (company scoped)
- `POST /tasks` (Manager / Team Lead)
- `GET /tasks` (company scoped)

## Tenant isolation rules
Company-owned documents include `company_id`. Company endpoints derive that ID from the authenticated user, never from a client-provided company ID. Super Admin is platform-scoped and must explicitly select a company context before performing company-level work.

## Important scope note
This is a secure-minded MVP foundation, not a finished payroll/legal-compliance system. Before production, add comprehensive automated tests, refresh-token/session revocation, password reset, rate limiting, audit events, stricter employee reporting-line rules, payroll validation, backups, monitoring, and deployment secrets management.
