from flask import Blueprint, request

from ..extensions import db
from ..models import Course, Department, Semester, Student, User
from ..services.validation_service import department_errors, user_errors
from ..utils.decorators import role_required
from ..utils.pagination import paginate_query
from ..utils.validators import api_error, api_success, normalize_username, require_fields

admin_bp = Blueprint("admin", __name__)


def list_payload(query):
    items, meta = paginate_query(query, request.args.get("page"), request.args.get("limit"))
    return api_success([item.to_dict() for item in items], pagination=meta)


@admin_bp.get("/dashboard")
@role_required("admin")
def dashboard():
    return api_success(
        {
            "departments": Department.query.filter_by(is_active=True).count(),
            "hods": User.query.filter_by(role="hod", is_active=True).count(),
            "staffs": User.query.filter_by(role="staff", is_active=True).count(),
        }
    )


@admin_bp.get("/departments")
@role_required("admin")
def departments():
    return list_payload(Department.query.order_by(Department.name))


@admin_bp.post("/departments")
@role_required("admin")
def create_department():
    data = request.get_json() or {}
    errors = require_fields(data, ["name", "code"])
    errors.update(department_errors(data))
    if errors:
        return api_error("Validation failed", 400, errors)
    department = Department(name=data["name"].strip(), code=data["code"].strip().upper())
    db.session.add(department)
    db.session.commit()
    return api_success(department.to_dict(), "Department created", 201)


@admin_bp.put("/departments/<int:department_id>")
@role_required("admin")
def update_department(department_id):
    department = Department.query.get_or_404(department_id)
    data = request.get_json() or {}
    errors = department_errors({**department.to_dict(), **data}, department)
    if errors:
        return api_error("Validation failed", 400, errors)
    if "name" in data:
        department.name = data["name"].strip()
    if "code" in data:
        department.code = data["code"].strip().upper()
    if "is_active" in data:
        department.is_active = bool(data["is_active"])
    db.session.commit()
    return api_success(department.to_dict(), "Department updated")


@admin_bp.delete("/departments/<int:department_id>")
@role_required("admin")
def delete_department(department_id):
    department = Department.query.get_or_404(department_id)
    blockers = {
        "hod": department.hod_user_id is not None,
        "staff": User.query.filter_by(role="staff", department_id=department.id, is_active=True).count() > 0,
        "semesters": Semester.query.filter_by(department_id=department.id, is_active=True).count() > 0,
        "courses": Course.query.filter_by(department_id=department.id, is_active=True).count() > 0,
        "students": Student.query.filter_by(department_id=department.id, is_active=True).count() > 0,
    }
    active_blockers = [key for key, value in blockers.items() if value]
    if active_blockers:
        return api_error("Cannot delete department with active dependencies", 422, {"dependencies": active_blockers})
    department.is_active = False
    db.session.commit()
    return "", 204


def user_query(role):
    query = User.query.filter_by(role=role)
    department_id = request.args.get("department_id")
    if department_id:
        query = query.filter_by(department_id=department_id)
    return query.order_by(User.full_name)


@admin_bp.get("/users/<role>s")
@role_required("admin")
def users(role):
    if role not in {"hod", "staff"}:
        return api_error("Invalid role", 404)
    return list_payload(user_query(role))


@admin_bp.post("/users/<role>s")
@role_required("admin")
def create_user(role):
    if role not in {"hod", "staff"}:
        return api_error("Invalid role", 404)
    data = request.get_json() or {}
    errors = require_fields(data, ["username", "email", "full_name", "department_id", "default_password"])
    errors.update(user_errors(data, role))
    if errors:
        return api_error("Validation failed", 400, errors)
    user = User(
        username=normalize_username(data["username"]),
        email=data["email"].strip().lower(),
        role=role,
        department_id=data["department_id"],
        full_name=data["full_name"].strip(),
        phone=data.get("phone"),
        is_first_login=True,
    )
    user.set_password(data["default_password"])
    db.session.add(user)
    db.session.flush()
    if role == "hod":
        department = Department.query.get(data["department_id"])
        if department.hod_user_id and department.hod_user_id != user.id:
            return api_error("Department already has a HOD", 409)
        department.hod_user_id = user.id
    db.session.commit()
    return api_success(user.to_dict(), f"{role.upper()} created", 201)


@admin_bp.put("/users/<role>s/<int:user_id>")
@role_required("admin")
def update_user(role, user_id):
    user = User.query.filter_by(id=user_id, role=role).first_or_404()
    data = request.get_json() or {}
    merged = {**user.to_dict(), **data}
    errors = user_errors(merged, role, user)
    if errors:
        return api_error("Validation failed", 400, errors)
    for field in ("email", "full_name", "phone", "department_id", "is_active"):
        if field in data:
            setattr(user, field, data[field])
    db.session.commit()
    return api_success(user.to_dict(), "User updated")


@admin_bp.delete("/users/<role>s/<int:user_id>")
@role_required("admin")
def delete_user(role, user_id):
    if role not in {"hod", "staff"}:
        return api_error("Invalid role", 404)
    user = User.query.filter_by(id=user_id, role=role).first_or_404()
    user.is_active = False
    if role == "hod":
        department = Department.query.filter_by(hod_user_id=user.id).first()
        if department:
            department.hod_user_id = None
    db.session.commit()
    return "", 204


@admin_bp.post("/reset-password/<int:user_id>")
@role_required("admin")
def reset_password(user_id):
    data = request.get_json() or {}
    password = data.get("default_password")
    if not password:
        return api_error("default_password is required", 400)
    user = User.query.get_or_404(user_id)
    user.set_password(password)
    user.is_first_login = True
    db.session.commit()
    return api_success(user.to_dict(), "Password reset")
