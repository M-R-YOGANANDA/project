from flask import Blueprint, request

from ..extensions import db
from ..models import CollegeSettings
from ..utils.decorators import role_required
from ..utils.validators import api_success

college_bp = Blueprint("college", __name__)


def settings_row():
    settings = CollegeSettings.query.first()
    if not settings:
        settings = CollegeSettings(college_name="Your College Name")
        db.session.add(settings)
        db.session.commit()
    return settings


@college_bp.get("/settings")
def get_settings():
    return api_success(settings_row().to_dict())


@college_bp.put("/settings")
@role_required("admin")
def update_settings():
    settings = settings_row()
    data = request.get_json() or {}
    for field in ("college_name", "address", "phone", "email", "logo_path"):
        if field in data:
            setattr(settings, field, data[field])
    db.session.commit()
    return api_success(settings.to_dict(), "Settings updated")
