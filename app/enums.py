"""Fixed vocabularies used across models, schemas and templates."""
from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    HOD = "hod"          # head of department
    STAFF = "staff"
    CITIZEN = "citizen"


class Category(str, Enum):
    """Complaint categories. HODs and staff belong to one of these departments."""
    ROADS = "Roads & Potholes"
    WATER = "Water Supply"
    ELECTRICITY = "Electricity"
    SANITATION = "Sanitation & Waste"
    STREETLIGHTS = "Street Lights"
    DRAINAGE = "Drainage & Flooding"
    PARKS = "Parks & Public Spaces"
    OTHER = "Other"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class Status(str, Enum):
    REPORTED = "Reported"                    # citizen filed it
    ASSIGNED_HOD = "Assigned to HOD"         # admin assigned it
    ASSIGNED_STAFF = "Assigned to Staff"     # HOD assigned it
    IN_PROGRESS = "In Progress"              # staff started work
    WORK_COMPLETED = "Work Completed"        # staff reported back to HOD
    RESOLVED = "Resolved"                    # HOD verified and closed
    REJECTED = "Rejected"
