from datetime import datetime

from ..extensions import db


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    usn = db.Column(db.String(20), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.Enum("M", "F", "O"))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = db.relationship("Department")
    enrollments = db.relationship("StudentSemesterEnrollment", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "usn": self.usn,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "department_id": self.department_id,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "is_active": self.is_active,
        }


class StudentSemesterEnrollment(db.Model):
    __tablename__ = "student_semester_enrollment"
    __table_args__ = (db.UniqueConstraint("student_id", "semester_id"),)

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id", ondelete="SET NULL"))
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("Student")
    semester = db.relationship("Semester")
    batch = db.relationship("Batch")

    def to_dict(self):
        data = self.student.to_dict()
        data.update(
            {
                "enrollment_id": self.id,
                "semester_id": self.semester_id,
                "batch_id": self.batch_id,
                "batch_name": self.batch.batch_name if self.batch else None,
            }
        )
        return data
