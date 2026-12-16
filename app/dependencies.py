"""Reusable FastAPI dependencies: who is logged in, and what may they do."""
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from . import models
from .database import get_db


def get_current_user(request: Request, db: Session = Depends(get_db)) -> models.User:
    user_id = request.session.get("user_id")
    user = db.get(models.User, user_id) if user_id else None
    if not user:
        # 303 + Location header = redirect to the login page
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def require_roles(*roles: str):
    """Use as: user = Depends(require_roles('admin', 'hod'))"""
    def checker(user: models.User = Depends(get_current_user)) -> models.User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="You do not have permission to do this.")
        return user
    return checker


def get_issue_or_404(db: Session, issue_id: int) -> models.Issue:
    issue = db.get(models.Issue, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    return issue
