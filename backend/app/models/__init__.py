from .attendance import AttendanceRecord, AttendanceWindow
from .batch import Batch
from .college_settings import CollegeSettings
from .course import Course
from .department import Department
from .ia_marks import IAMarks, QuestionPaper
from .internal import Internal
from .semester import Semester
from .student import Student, StudentSemesterEnrollment
from .user import User
from ..extensions import db


class TokenBlacklist(db.Model):
    __tablename__ = "token_blacklist"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())


__all__ = [
    "AttendanceRecord",
    "AttendanceWindow",
    "Batch",
    "CollegeSettings",
    "Course",
    "Department",
    "IAMarks",
    "Internal",
    "QuestionPaper",
    "Semester",
    "Student",
    "StudentSemesterEnrollment",
    "TokenBlacklist",
    "User",
]
