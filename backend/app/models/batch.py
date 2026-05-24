from datetime import datetime

from ..extensions import db


class Batch(db.Model):
    __tablename__ = "batches"
    __table_args__ = (db.UniqueConstraint("semester_id", "batch_name"),)

    id = db.Column(db.Integer, primary_key=True)
    semester_id = db.Column(db.Integer, db.ForeignKey("semesters.id", ondelete="CASCADE"), nullable=False)
    batch_name = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    semester = db.relationship("Semester")

    def to_dict(self):
        return {"id": self.id, "semester_id": self.semester_id, "batch_name": self.batch_name}
