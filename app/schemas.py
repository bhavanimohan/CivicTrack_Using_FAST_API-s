"""Pydantic schemas: validation of form data."""
import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from .enums import Category, Role

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterData(BaseModel):
    """Citizen self-registration."""
    name: str = Field(..., min_length=2, max_length=100)
    email: str
    password: str = Field(..., min_length=6, max_length=50)

    @field_validator("email")
    @classmethod
    def check_email(cls, v):
        v = v.strip().lower()
        if not _EMAIL_RE.match(v):
            raise ValueError("Enter a valid email address")
        return v


class UserCreateData(RegisterData):
    """Admin creating an admin, HOD or staff account."""
    role: Role
    department: Optional[Category] = None

    @model_validator(mode="after")
    def department_needed(self):
        if self.role in (Role.HOD, Role.STAFF) and self.department is None:
            raise ValueError("Choose a department for HOD and staff")
        return self


class IssueData(BaseModel):
    """Used when a citizen files or edits a complaint."""
    title: str = Field(..., min_length=5, max_length=150)
    description: str = Field(..., min_length=10)
    category: Category
    location: str = Field(..., min_length=3, max_length=200)
