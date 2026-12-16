"""Complaint pages every logged-in user can reach: dashboard, file, view, edit, delete."""
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

from .. import crud_issue, crud_user, schemas
from ..database import get_db
from ..dependencies import get_current_user, get_issue_or_404, require_roles
from ..enums import Category, Priority, Role, Status
from ..services import permissions as perm
from ..services import uploads
from ..templating import render
from ..utils import field_errors, redirect

router = APIRouter(include_in_schema=False)

HOD_STATUS_CHOICES = [Status.IN_PROGRESS, Status.RESOLVED, Status.REJECTED]


# ---------- Dashboard (each role sees its own complaints) ----------
@router.get("/")
def dashboard(request: Request, status: Optional[str] = None, category: Optional[str] = None,
              q: Optional[str] = None, user=Depends(get_current_user),
              db: Session = Depends(get_db)):
    issues = crud_issue.get_issues_for_user(db, user, status or None, category or None, q or None)
    return render(request, "index.html", user, {
        "issues": issues, "stats": crud_issue.get_stats(db, user),
        "f_status": status or "", "f_category": category or "", "q": q or "",
        "categories": list(Category), "statuses": list(Status)})


# ---------- Create (citizens only) ----------
@router.get("/issues/new")
def new_form(request: Request, user=Depends(require_roles(Role.CITIZEN.value))):
    return render(request, "issue_form.html", user, {
        "mode": "create", "action": "/issues/new", "form": {}, "errors": {},
        "categories": list(Category), "issue": None})


@router.post("/issues/new")
def create(request: Request, title: str = Form(""), description: str = Form(""),
           category: str = Form(""), location: str = Form(""),
           photo: Optional[UploadFile] = File(None),
           user=Depends(require_roles(Role.CITIZEN.value)), db: Session = Depends(get_db)):
    form = dict(title=title.strip(), description=description.strip(),
                category=category, location=location.strip())
    errors = {}
    try:
        data = schemas.IssueData(**form)
    except ValidationError as exc:
        errors = field_errors(exc)
    photo_error = uploads.check_photo(photo, required=True)
    if photo_error:
        errors["photo"] = photo_error
    if errors:
        return render(request, "issue_form.html", user, {
            "mode": "create", "action": "/issues/new", "form": form, "errors": errors,
            "categories": list(Category), "issue": None}, status_code=422)
    issue = crud_issue.create_issue(db, data, user, uploads.save_photo(photo))
    return redirect(f"/issues/{issue.id}", msg="Complaint filed. You can track it here.")


# ---------- Detail ----------
@router.get("/issues/{issue_id}")
def detail(request: Request, issue_id: int, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    if not perm.can_view(user, issue):
        raise HTTPException(status_code=403, detail="This complaint is not available to you.")

    hods = crud_user.list_users(db, role=Role.HOD.value)
    hods.sort(key=lambda h: h.department != issue.category)   # matching department first
    staff_options = (crud_user.list_users(db, role=Role.STAFF.value, department=issue.hod.department)
                     if issue.hod else [])
    manage = perm.can_manage_as_hod(user, issue)
    return render(request, "issue_detail.html", user, {
        "issue": issue,
        "hods": hods, "staff_options": staff_options, "priorities": list(Priority),
        "status_choices": list(Status) if perm.is_admin(user) else HOD_STATUS_CHOICES,
        "can_assign_hod": perm.is_admin(user),
        "can_assign_staff": manage and issue.assigned_hod_id is not None,
        "can_set_status": manage,
        "can_start": perm.is_assigned_staff(user, issue) and issue.status == Status.ASSIGNED_STAFF.value,
        "can_complete": perm.is_assigned_staff(user, issue)
                        and issue.status in (Status.ASSIGNED_STAFF.value, Status.IN_PROGRESS.value),
        "can_edit": perm.can_edit(user, issue)})


# ---------- Edit ----------
@router.get("/issues/{issue_id}/edit")
def edit_form(request: Request, issue_id: int, user=Depends(get_current_user),
              db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    if not perm.can_edit(user, issue):
        raise HTTPException(status_code=403, detail="This complaint can no longer be edited.")
    form = {k: getattr(issue, k) for k in ("title", "description", "category", "location")}
    return render(request, "issue_form.html", user, {
        "mode": "edit", "action": f"/issues/{issue_id}/edit", "form": form, "errors": {},
        "categories": list(Category), "issue": issue})


@router.post("/issues/{issue_id}/edit")
def edit(request: Request, issue_id: int, title: str = Form(""), description: str = Form(""),
         category: str = Form(""), location: str = Form(""),
         photo: Optional[UploadFile] = File(None),
         user=Depends(get_current_user), db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    if not perm.can_edit(user, issue):
        raise HTTPException(status_code=403, detail="This complaint can no longer be edited.")
    form = dict(title=title.strip(), description=description.strip(),
                category=category, location=location.strip())
    errors = {}
    try:
        data = schemas.IssueData(**form)
    except ValidationError as exc:
        errors = field_errors(exc)
    photo_error = uploads.check_photo(photo, required=False)
    if photo_error:
        errors["photo"] = photo_error
    if errors:
        return render(request, "issue_form.html", user, {
            "mode": "edit", "action": f"/issues/{issue_id}/edit", "form": form,
            "errors": errors, "categories": list(Category), "issue": issue}, status_code=422)
    new_photo = None
    if uploads.has_file(photo):
        uploads.delete_photo(issue.photo_path)
        new_photo = uploads.save_photo(photo)
    crud_issue.update_details(db, issue, data, user, new_photo)
    return redirect(f"/issues/{issue_id}", msg="Complaint updated.")


# ---------- Delete ----------
@router.post("/issues/{issue_id}/delete")
def delete(issue_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    issue = get_issue_or_404(db, issue_id)
    if not perm.can_edit(user, issue):          # same rule as editing
        raise HTTPException(status_code=403, detail="This complaint can no longer be deleted.")
    uploads.delete_photo(issue.photo_path)
    crud_issue.delete_issue(db, issue)
    return redirect("/", msg="Complaint deleted.")
