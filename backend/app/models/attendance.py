from datetime import datetime

from ..extensions import db


class AttendanceWindow(db.Model):
    __tablename__ = "attendance_windows"
    __table_args__ = (db.UniqueConstraint("course_id", "semester_id", "batch_id", "window_date"),)

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id", ondelete="SET NULL"))
    opened_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_open = db.Column(db.Boolean, default=True)
    is_finalized = db.Column(db.Boolean, default=False)
    window_date = db.Column(db.Date, nullable=False)
    opened_at = db.Column(db.DateTime, default=datetime.utcnow)
    closed_at = db.Column(db.DateTime)

    course = db.relationship("Course")
    semester = db.relationship("Semester")
    batch = db.relationship("Batch")
    opener = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "course_id": self.course_id,
            "course_name": self.course.course_name if self.course else None,
            "course_code": self.course.course_code if self.course else None,
            "semester_id": self.semester_id,
            "batch_id": self.batch_id,
            "batch_name": self.batch.batch_name if self.batch else None,
            "opened_by": self.opened_by,
            "is_open": self.is_open,
            "is_finalized": self.is_finalized,
            "window_date": self.window_date.isoformat() if self.window_date else None,
        }


class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"
    __table_args__ = (db.UniqueConstraint("window_id", "student_id"),)

    id = db.Column(db.Integer, primary_key=True)
    window_id = db.Column(db.Integer, db.ForeignKey("attendance_windows.id", ondelete="CASCADE"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    status = db.Column(db.Enum("P", "A", "OD", "ML"), nullable=False, default="A")
    entered_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    entered_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    window = db.relationship("AttendanceWindow")
    student = db.relationship("Student")
    staff = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "window_id": self.window_id,
            "student_id": self.student_id,
            "usn": self.student.usn if self.student else None,
            "student_name": self.student.full_name if self.student else None,
            "status": self.status,
            "entered_by": self.entered_by,
        }
