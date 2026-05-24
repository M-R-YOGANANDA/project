from functools import wraps

from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from ..models import User
from .validators import api_error


def current_user():
    identity = get_jwt_identity()
    return User.query.get(int(identity)) if identity else None


def role_required(*roles):
    def outer(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            if claims.get("role") not in roles:
                return api_error("Forbidden", 403)
            user = current_user()
            if not user or not user.is_active:
                return api_error("User inactive", 403)
            return fn(*args, **kwargs)

        return wrapper

    return outer


def hod_department_id():
    user = current_user()
    return user.department_id if user else None
