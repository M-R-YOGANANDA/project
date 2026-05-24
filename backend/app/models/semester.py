from datetime import datetime

from ..extensions import db


class Semester(db.Model):
    __tablename__ = "semesters"
    __table_args__ = (db.UniqueConstraint("department_id", "sem_number", "academic_year"),)

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    sem_number = db.Column(db.Integer, nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    department = db.relationship("Department")

    def to_dict(self):
        return {
            "id": self.id,
            "department_id": self.department_id,
            "name": self.name,
            "sem_number": self.sem_number,
            "academic_year": self.academic_year,
            "is_active": self.is_active,
        }
