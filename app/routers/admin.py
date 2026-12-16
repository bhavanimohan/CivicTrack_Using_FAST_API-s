"""Admin only: assign complaints to an HOD, and manage user accounts."""
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy.orm import Session

from .. import crud_issue, crud_user, schemas
from ..database import get_db
from ..dependencies import get_issue_or_404, require_roles
from ..enums import Category, Priority, Role
from ..templating import render
from ..utils import field_errors, redirect

router = APIRouter(include_in_schema=False)
admin_only = require_roles(Role.ADMIN.value)


# ---------- Step 1 of the workflow: admin -> HOD ----------
@router.post("/issues/{issue_id}/assign-hod")
def assign_hod(issue_id: int, hod_id: int = Form(...), priority: str = Form(...),
               admin=Depends(admin_only), db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    hod = crud_user.get_by_id(db, hod_id)
    if not hod or hod.role != Role.HOD.value:
        return redirect(f"/issues/{issue_id}", error="Choose a valid head of department.")
    try:
        level = Priority(priority)
    except ValueError:
        return redirect(f"/issues/{issue_id}", error="Choose a valid priority.")
    crud_issue.assign_to_hod(db, issue, hod, level.value, admin)
    return redirect(f"/issues/{issue_id}", msg=f"Assigned to {hod.name}.")


# ---------- User management ----------
@router.get("/admin/users")
def users_page(request: Request, admin=Depends(admin_only), db: Session = Depends(get_db)):
    return render(request, "admin_users.html", admin, {"users": crud_user.list_users(db)})


@router.get("/admin/users/new")
def new_user_form(request: Request, admin=Depends(admin_only)):
    return render(request, "admin_user_form.html", admin, {
        "form": {}, "errors": {}, "roles": [Role.HOD, Role.STAFF, Role.ADMIN],
        "categories": list(Category)})


@router.post("/admin/users/new")
def create_user(request: Request, name: str = Form(""), email: str = Form(""),
                password: str = Form(""), role: str = Form(""), department: str = Form(""),
                admin=Depends(admin_only), db: Session = Depends(get_db)):
    form = {"name": name, "email": email, "role": role, "department": department}
    ctx = {"form": form, "roles": [Role.HOD, Role.STAFF, Role.ADMIN], "categories": list(Category)}
    try:
        data = schemas.UserCreateData(name=name, email=email, password=password, role=role,
                                      department=department or None)
    except ValidationError as exc:
        return render(request, "admin_user_form.html", admin,
                      {**ctx, "errors": field_errors(exc)}, status_code=422)
    if crud_user.get_by_email(db, data.email):
        return render(request, "admin_user_form.html", admin,
                      {**ctx, "errors": {"email": "This email is already registered."}},
                      status_code=422)
    dept = data.department if data.role in (Role.HOD, Role.STAFF) else None
    crud_user.create_user(db, data.name, data.email, data.password, data.role, dept)
    return redirect("/admin/users", msg=f"Account created for {data.name}.")


@router.post("/admin/users/{user_id}/delete")
def delete_user(user_id: int, admin=Depends(admin_only), db: Session = Depends(get_db)):
    target = crud_user.get_by_id(db, user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found.")
    if target.role not in (Role.HOD.value, Role.STAFF.value):
        return redirect("/admin/users", error="Only HOD and staff accounts can be removed here.")
    if crud_user.has_assigned_issues(db, target):
        return redirect("/admin/users", error=f"{target.name} still has assigned complaints. Reassign them first.")
    crud_user.delete_user(db, target)
    return redirect("/admin/users", msg="Account removed.")
