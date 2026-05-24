from datetime import datetime

from ..extensions import db


class IAMarks(db.Model):
    __tablename__ = "ia_marks"
    __table_args__ = (db.UniqueConstraint("internal_id", "student_id"),)

    id = db.Column(db.Integer, primary_key=True)
    internal_id = db.Column(db.Integer, db.ForeignKey("internals.id", ondelete="CASCADE"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    marks_obtained = db.Column(db.Numeric(5, 2))
    entered_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    entered_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    internal = db.relationship("Internal")
    student = db.relationship("Student")
    staff = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "internal_id": self.internal_id,
            "student_id": self.student_id,
            "usn": self.student.usn if self.student else None,
            "student_name": self.student.full_name if self.student else None,
            "marks_obtained": float(self.marks_obtained) if self.marks_obtained is not None else None,
            "entered_by": self.entered_by,
        }


class QuestionPaper(db.Model):
    __tablename__ = "question_papers"

    id = db.Column(db.Integer, primary_key=True)
    internal_id = db.Column(db.Integer, db.ForeignKey("internals.id", ondelete="CASCADE"), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    original_name = db.Column(db.String(200), nullable=False)
    file_size_kb = db.Column(db.Integer)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    internal = db.relationship("Internal")
    uploader = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "internal_id": self.internal_id,
            "internal_name": self.internal.name if self.internal else None,
            "semester_id": self.internal.semester_id if self.internal else None,
            "uploaded_by": self.uploaded_by,
            "uploader_name": self.uploader.full_name if self.uploader else None,
            "original_name": self.original_name,
            "file_size_kb": self.file_size_kb,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }
