from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required, set_refresh_cookies, unset_jwt_cookies

from ..extensions import db
from ..models import TokenBlacklist, User
from ..services.auth_service import authenticate
from ..utils.validators import api_error, api_success, validate_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/login")
def login():
    data = request.get_json() or {}
    payload, error, status = authenticate(data.get("username"), data.get("password"))
    if error:
        return api_error(error, status)
    response = jsonify(api_success(payload, "Login successful")[0])
    set_refresh_cookies(response, payload["refresh_token"])
    return response


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    data = request.get_json() or {}
    user = User.query.get(int(get_jwt_identity()))
    if not user or not user.check_password(data.get("old_password", "")):
        return api_error("Old password is incorrect", 400)
    new_password = data.get("new_password", "")
    if new_password != data.get("confirm_password"):
        return api_error("Password confirmation does not match", 400)
    if not validate_password(new_password):
        return api_error("Password must be 8+ chars with uppercase, lowercase, digit, and special char", 400)
    user.set_password(new_password)
    user.is_first_login = False
    db.session.commit()
    return api_success(user.to_dict(), "Password changed")


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    from flask_jwt_extended import create_access_token

    user = User.query.get(int(get_jwt_identity()))
    if not user or not user.is_active:
        return api_error("User inactive", 403)
    claims = {"role": user.role, "department_id": user.department_id}
    return api_success({"access_token": create_access_token(identity=str(user.id), additional_claims=claims)})


@auth_bp.post("/logout")
@jwt_required(optional=True)
def logout():
    claims = get_jwt()
    if claims:
        db.session.add(TokenBlacklist(jti=claims["jti"], expires_at=datetime.fromtimestamp(claims["exp"])))
        db.session.commit()
    response = jsonify(api_success(message="Logged out")[0])
    unset_jwt_cookies(response)
    return response
