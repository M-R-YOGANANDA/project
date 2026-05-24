from datetime import datetime, timedelta

from flask_jwt_extended import create_access_token, create_refresh_token

from ..extensions import db
from ..models import User
from ..utils.validators import normalize_username


def authenticate(username, password):
    user = User.query.filter_by(username=normalize_username(username)).first()
    now = datetime.utcnow()
    if not user or not user.is_active:
        return None, "Invalid username or password", 401
    if user.locked_until and user.locked_until > now:
        return None, "Account locked. Try again later.", 429
    if not user.check_password(password):
        user.failed_attempts = (user.failed_attempts or 0) + 1
        if user.failed_attempts >= 5:
            user.locked_until = now + timedelta(minutes=15)
        db.session.commit()
        return None, "Invalid username or password", 401
    user.failed_attempts = 0
    user.locked_until = None
    db.session.commit()
    claims = {"role": user.role, "department_id": user.department_id}
    return {
        "access_token": create_access_token(identity=str(user.id), additional_claims=claims),
        "refresh_token": create_refresh_token(identity=str(user.id), additional_claims=claims),
        "user": user.to_dict(),
        "role": user.role,
        "is_first_login": user.is_first_login,
    }, None, 200
