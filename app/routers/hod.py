"""Head of department (and admin): assign staff, verify and update status."""
from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy.orm import Session

from .. import crud_issue, crud_user
from ..database import get_db
from ..dependencies import get_issue_or_404, require_roles
from ..enums import Role, Status
from ..services.permissions import can_manage_as_hod, is_admin
from ..utils import redirect

router = APIRouter(include_in_schema=False)
hod_or_admin = require_roles(Role.HOD.value, Role.ADMIN.value)


def _managed_issue(db, issue_id, user):
    issue = get_issue_or_404(db, issue_id)
    if not can_manage_as_hod(user, issue):
        raise HTTPException(status_code=403, detail="This complaint is not assigned to you.")
    return issue


# ---------- Step 2 of the workflow: HOD -> staff ----------
@router.post("/issues/{issue_id}/assign-staff")
def assign_staff(issue_id: int, staff_id: int = Form(...),
                 user=Depends(hod_or_admin), db: Session = Depends(get_db)):
    issue = _managed_issue(db, issue_id, user)
    if not issue.hod:
        return redirect(f"/issues/{issue_id}", error="Assign a head of department first.")
    staff = crud_user.get_by_id(db, staff_id)
    if (not staff or staff.role != Role.STAFF.value
            or staff.department != issue.hod.department):
        return redirect(f"/issues/{issue_id}", error="Choose a staff member from the department.")
    crud_issue.assign_to_staff(db, issue, staff, user)
    return redirect(f"/issues/{issue_id}", msg=f"Assigned to {staff.name}.")


# ---------- Last step: HOD verifies and updates the status ----------
@router.post("/issues/{issue_id}/status")
def update_status(issue_id: int, status: str = Form(...), note: str = Form(""),
                  user=Depends(hod_or_admin), db: Session = Depends(get_db)):
    issue = _managed_issue(db, issue_id, user)
    try:
        new_status = Status(status)
    except ValueError:
        return redirect(f"/issues/{issue_id}", error="Choose a valid status.")
    if not is_admin(user) and new_status not in (Status.IN_PROGRESS, Status.RESOLVED, Status.REJECTED):
        raise HTTPException(status_code=403, detail="You cannot set this status.")
    crud_issue.set_status(db, issue, new_status, user, note.strip() or None)
    return redirect(f"/issues/{issue_id}", msg=f"Status updated to {new_status.value}.")
