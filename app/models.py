"""SQLAlchemy ORM models (database tables)."""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base
from .enums import Priority, Role, Status


def _now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), nullable=False, default=Role.CITIZEN.value)
    department = Column(String(50), nullable=True)   # only for HOD and staff
    created_at = Column(DateTime, default=_now)


class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    location = Column(String(200), nullable=False)
    photo_path = Column(String(200), nullable=True)      # file name inside static/uploads
    priority = Column(String(20), nullable=False, default=Priority.MEDIUM.value)
    status = Column(String(20), nullable=False, default=Status.REPORTED.value, index=True)
    completion_note = Column(Text, nullable=True)         # written by staff when work is done

    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_hod_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_staff_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    reporter = relationship("User", foreign_keys=[reporter_id])
    hod = relationship("User", foreign_keys=[assigned_hod_id])
    staff = relationship("User", foreign_keys=[assigned_staff_id])
    logs = relationship("IssueLog", order_by="IssueLog.id", cascade="all, delete-orphan")


class IssueLog(Base):
    """Timeline entry: who did what to a complaint."""
    __tablename__ = "issue_logs"

    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(300), nullable=False)
    created_at = Column(DateTime, default=_now)

    user = relationship("User")
