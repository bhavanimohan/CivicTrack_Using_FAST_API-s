"""Who is allowed to do what with a complaint (all rules in one place)."""
from ..enums import Role, Status


def is_admin(user) -> bool:
    return user.role == Role.ADMIN.value


def can_view(user, issue) -> bool:
    if is_admin(user):
        return True
    if user.role == Role.HOD.value:
        return issue.assigned_hod_id == user.id
    if user.role == Role.STAFF.value:
        return issue.assigned_staff_id == user.id
    return issue.reporter_id == user.id          # citizen


def can_manage_as_hod(user, issue) -> bool:
    """Admin can do everything an HOD can do."""
    return is_admin(user) or (user.role == Role.HOD.value and issue.assigned_hod_id == user.id)


def can_edit(user, issue) -> bool:
    """Admin always; the citizen only while nobody has picked the complaint up."""
    if is_admin(user):
        return True
    return (user.role == Role.CITIZEN.value and issue.reporter_id == user.id
            and issue.status == Status.REPORTED.value)


def is_assigned_staff(user, issue) -> bool:
    return user.role == Role.STAFF.value and issue.assigned_staff_id == user.id
