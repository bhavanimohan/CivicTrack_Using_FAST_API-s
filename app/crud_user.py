"""Database operations for users."""
from typing import Optional

from sqlalchemy.orm import Session

from . import models
from .security import hash_password


def get_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.get(models.User, user_id)


def get_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email.strip().lower()).first()


def list_users(db: Session, role: Optional[str] = None, department: Optional[str] = None):
    query = db.query(models.User)
    if role:
        query = query.filter(models.User.role == role)
    if department:
        query = query.filter(models.User.department == department)
    return query.order_by(models.User.role, models.User.name).all()


def create_user(db: Session, name, email, password, role, department=None) -> models.User:
    user = models.User(name=name.strip(), email=email.strip().lower(),
                       password_hash=hash_password(password),
                       role=getattr(role, "value", role),
                       department=getattr(department, "value", department))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def has_assigned_issues(db: Session, user: models.User) -> bool:
    return db.query(models.Issue).filter(
        (models.Issue.assigned_hod_id == user.id) | (models.Issue.assigned_staff_id == user.id)
    ).count() > 0


def delete_user(db: Session, user: models.User) -> None:
    db.delete(user)
    db.commit()
