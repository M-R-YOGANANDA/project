from datetime import datetime

from ..extensions import db


class Internal(db.Model):
    __tablename__ = "internals"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    internal_type = db.Column(db.String(50), nullable=False)
    max_marks = db.Column(db.Numeric(5, 2), nullable=False)
    exam_date = db.Column(db.Date)
    is_window_open = db.Column(db.Boolean, default=False)
    is_finalized = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = db.relationship("Department")
    semester = db.relationship("Semester")
    creator = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "department_id": self.department_id,
            "semester_id": self.semester_id,
            "name": self.name,
            "internal_type": self.internal_type,
            "max_marks": float(self.max_marks),
            "exam_date": self.exam_date.isoformat() if self.exam_date else None,
            "is_window_open": self.is_window_open,
            "is_finalized": self.is_finalized,
            "created_by": self.created_by,
        }
