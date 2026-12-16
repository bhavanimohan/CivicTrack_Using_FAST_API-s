"""Creates the first admin account so that someone can log in."""
from . import crud_user
from .enums import Role

ADMIN_EMAIL = "admin@civictrack.com"
ADMIN_PASSWORD = "admin123"   # change this after first login / before real use


def seed_admin(db) -> None:
    if not crud_user.list_users(db, role=Role.ADMIN.value):
        crud_user.create_user(db, "Administrator", ADMIN_EMAIL, ADMIN_PASSWORD, Role.ADMIN)
