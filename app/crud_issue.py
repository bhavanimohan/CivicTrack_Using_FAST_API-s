"""Database operations for complaints (Create / Read / Update / Delete + workflow)."""
from typing import Optional

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from . import models
from .enums import Role, Status
from .services.priority import suggest_priority


def add_log(db: Session, issue: models.Issue, user: Optional[models.User], text: str) -> None:
    db.add(models.IssueLog(issue_id=issue.id, user_id=user.id if user else None, action=text))


# ---------- Create ----------
def create_issue(db: Session, data, reporter: models.User, photo_name: str) -> models.Issue:
    issue = models.Issue(
        title=data.title, description=data.description, category=data.category.value,
        location=data.location, photo_path=photo_name, reporter_id=reporter.id,
        priority=suggest_priority(data.title, data.description).value,
        status=Status.REPORTED.value)
    db.add(issue)
    db.flush()                       # gives the issue an id so we can log it
    add_log(db, issue, reporter, "Complaint filed")
    db.commit()
    db.refresh(issue)
    return issue


# ---------- Read ----------
def _visible(db: Session, user: models.User):
    """Each role only sees its own complaints (admin sees all)."""
    query = db.query(models.Issue)
    if user.role == Role.ADMIN.value:
        return query
    if user.role == Role.HOD.value:
        return query.filter(models.Issue.assigned_hod_id == user.id)
    if user.role == Role.STAFF.value:
        return query.filter(models.Issue.assigned_staff_id == user.id)
    return query.filter(models.Issue.reporter_id == user.id)


def get_issues_for_user(db: Session, user, status=None, category=None, search=None):
    query = _visible(db, user)
    if status:
        query = query.filter(models.Issue.status == status)
    if category:
        query = query.filter(models.Issue.category == category)
    if search:
        like = f"%{search}%"
        query = query.filter(or_(models.Issue.title.ilike(like),
                                 models.Issue.description.ilike(like),
                                 models.Issue.location.ilike(like)))
    return query.order_by(models.Issue.created_at.desc()).all()


def get_stats(db: Session, user: models.User) -> dict:
    rows = dict(_visible(db, user).with_entities(models.Issue.status, func.count(models.Issue.id))
                .group_by(models.Issue.status).all())
    counts = {s.value: rows.get(s.value, 0) for s in Status}
    counts["total"] = sum(rows.values())
    return counts


# ---------- Update ----------
def update_details(db, issue, data, user, photo_name=None):
    issue.title = data.title
    issue.description = data.description
    issue.category = data.category.value
    issue.location = data.location
    if photo_name:
        issue.photo_path = photo_name
    add_log(db, issue, user, "Complaint details edited")
    db.commit()


def assign_to_hod(db, issue, hod, priority, by):
    if issue.assigned_hod_id != hod.id:
        issue.assigned_staff_id = None            # new HOD picks the staff again
    issue.assigned_hod_id = hod.id
    issue.priority = priority
    issue.status = Status.ASSIGNED_HOD.value
    add_log(db, issue, by, f"Assigned to HOD {hod.name} ({hod.department}), priority {priority}")
    db.commit()


def assign_to_staff(db, issue, staff, by):
    issue.assigned_staff_id = staff.id
    issue.status = Status.ASSIGNED_STAFF.value
    issue.completion_note = None
    add_log(db, issue, by, f"Assigned to staff member {staff.name}")
    db.commit()


def set_status(db, issue, status: Status, user, note: Optional[str] = None):
    issue.status = status.value
    text = f"Status changed to {status.value}"
    if note:
        text += f": {note}"
    add_log(db, issue, user, text)
    db.commit()


def staff_complete(db, issue, user, note: str):
    issue.status = Status.WORK_COMPLETED.value
    issue.completion_note = note
    add_log(db, issue, user, f"Work completed, reported to HOD: {note}")
    db.commit()


# ---------- Delete ----------
def delete_issue(db: Session, issue: models.Issue) -> None:
    db.delete(issue)
    db.commit()
