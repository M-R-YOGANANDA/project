from datetime import datetime

from ..extensions import db


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (db.UniqueConstraint("department_id", "semester_id", "course_code"),)

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    course_code = db.Column(db.String(20), nullable=False)
    course_name = db.Column(db.String(150), nullable=False)
    credits = db.Column(db.Integer, default=3)
    staff_user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    department = db.relationship("Department")
    semester = db.relationship("Semester")
    staff = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "department_id": self.department_id,
            "semester_id": self.semester_id,
            "course_code": self.course_code,
            "course_name": self.course_name,
            "credits": self.credits,
            "staff_user_id": self.staff_user_id,
            "staff_name": self.staff.full_name if self.staff else None,
            "is_active": self.is_active,
        }
