from datetime import datetime

from ..extensions import db


class CollegeSettings(db.Model):
    __tablename__ = "college_settings"

    id = db.Column(db.Integer, primary_key=True)
    college_name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.Text)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    logo_path = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "college_name": self.college_name,
            "address": self.address,
            "phone": self.phone,
            "email": self.email,
            "logo_path": self.logo_path,
        }
