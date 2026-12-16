# CivicTrack – Intelligent Civic Issue Management and Resolution Platform

FastAPI + SQLAlchemy + SQLite + Jinja2 + Pydantic, with role-based login.

## Run
    python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000

First login (created automatically): admin@civictrack.com / admin123
(Delete civictrack.db if you used an older version of this project.)

## Workflow
1. Citizen registers, files a complaint with a photo   -> Reported
2. Admin assigns it to a Head of Department (HOD)      -> Assigned to HOD
3. HOD assigns it to a staff member of the department  -> Assigned to Staff
4. Staff starts work, then reports completion          -> In Progress / Work Completed
5. HOD verifies and updates the status                 -> Resolved (or Rejected)
Admin can do everything an HOD can, plus manage users and delete complaints.

## Structure
    app/main.py            app setup, sessions, error pages
    app/database.py        engine, session, Base, get_db
    app/models.py          User, Issue, IssueLog tables
    app/schemas.py         Pydantic validation
    app/enums.py           Role, Category, Priority, Status
    app/security.py        password hashing
    app/dependencies.py    login check + role check
    app/crud_user.py       user database operations
    app/crud_issue.py      complaint database operations + workflow steps
    app/seed.py            creates the first admin
    app/services/          priority.py, permissions.py, uploads.py
    app/routers/           auth, issues, admin, hod, staff
    app/templates/         Jinja2 pages
    app/static/            style.css, uploads/ (photos)
