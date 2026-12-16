"""Staff: start work and report completion back to the HOD."""
from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy.orm import Session

from .. import crud_issue
from ..database import get_db
from ..dependencies import get_issue_or_404, require_roles
from ..enums import Role, Status
from ..services.permissions import is_assigned_staff
from ..utils import redirect

router = APIRouter(include_in_schema=False)
staff_only = require_roles(Role.STAFF.value)


def _my_issue(db, issue_id, user):
    issue = get_issue_or_404(db, issue_id)
    if not is_assigned_staff(user, issue):
        raise HTTPException(status_code=403, detail="This task is not assigned to you.")
    return issue


@router.post("/issues/{issue_id}/start")
def start_work(issue_id: int, user=Depends(staff_only), db: Session = Depends(get_db)):
    issue = _my_issue(db, issue_id, user)
    if issue.status == Status.ASSIGNED_STAFF.value:
        crud_issue.set_status(db, issue, Status.IN_PROGRESS, user)
    return redirect(f"/issues/{issue_id}", msg="Marked as in progress.")


@router.post("/issues/{issue_id}/complete")
def complete(issue_id: int, note: str = Form(""),
             user=Depends(staff_only), db: Session = Depends(get_db)):
    issue = _my_issue(db, issue_id, user)
    note = note.strip()
    if len(note) < 5:
        return redirect(f"/issues/{issue_id}", error="Describe the work you did (at least 5 characters).")
    crud_issue.staff_complete(db, issue, user, note)
    return redirect(f"/issues/{issue_id}", msg="Reported to your HOD for verification.")
