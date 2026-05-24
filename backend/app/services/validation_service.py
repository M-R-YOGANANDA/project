from sqlalchemy import func

from ..models import Batch, Course, Department, Semester, Student, User
from ..utils.validators import (
    validate_academic_year,
    validate_credits,
    validate_email,
    validate_full_name,
    validate_not_future,
    validate_password,
    validate_phone,
    validate_semester_number,
    validate_student_age,
    validate_username,
    validate_usn,
)


def user_errors(data, role, existing_user=None):
    errors = {}
    username = (data.get("username") or "").strip().lower()
    email = (data.get("email") or "").strip().lower()
    department_id = data.get("department_id")
    if username and not validate_username(username):
        errors["username"] = "Use 3-30 letters, numbers, or underscore"
    if username:
        query = User.query.filter(func.lower(User.username) == username)
        if existing_user:
            query = query.filter(User.id != existing_user.id)
        if query.first():
            errors["username"] = "Username already exists"
    if email and not validate_email(email):
        errors["email"] = "Invalid email format"
    if email:
        query = User.query.filter(func.lower(User.email) == email)
        if existing_user:
            query = query.filter(User.id != existing_user.id)
        if query.first():
            errors["email"] = "Email already exists"
    if data.get("full_name") and not validate_full_name(data["full_name"]):
        errors["full_name"] = "Full name must be 2-150 chars without edge spaces"
    if not validate_phone(data.get("phone")):
        errors["phone"] = "Phone must be a valid 10-digit Indian mobile"
    if role in {"hod", "staff"}:
        department = Department.query.filter_by(id=department_id, is_active=True).first()
        if not department:
            errors["department_id"] = "Active department is required"
    if data.get("default_password") and not validate_password(data["default_password"]):
        errors["default_password"] = "Password must be 8+ chars with uppercase, lowercase, digit, and special char"
    return errors


def department_errors(data, existing=None):
    errors = {}
    name = (data.get("name") or "").strip()
    code = (data.get("code") or "").strip().upper()
    if name and not 2 <= len(name) <= 150:
        errors["name"] = "Name must be 2-150 characters"
    if code and (not 2 <= len(code) <= 10 or not code.isalnum()):
        errors["code"] = "Code must be 2-10 uppercase alphanumeric characters"
    if name:
        query = Department.query.filter(func.lower(Department.name) == name.lower())
        if existing:
            query = query.filter(Department.id != existing.id)
        if query.first():
            errors["name"] = "Department name already exists"
    if code:
        query = Department.query.filter(func.lower(Department.code) == code.lower())
        if existing:
            query = query.filter(Department.id != existing.id)
        if query.first():
            errors["code"] = "Department code already exists"
    return errors


def semester_errors(data, department_id, existing=None):
    errors = {}
    if not validate_semester_number(data.get("sem_number")):
        errors["sem_number"] = "Semester number must be 1-10"
    if not validate_academic_year(data.get("academic_year")):
        errors["academic_year"] = "Use YYYY-YY format"
    if data.get("sem_number") and data.get("academic_year"):
        query = Semester.query.filter_by(department_id=department_id, sem_number=data["sem_number"], academic_year=data["academic_year"])
        if existing:
            query = query.filter(Semester.id != existing.id)
        if query.first():
            errors["sem_number"] = "Semester already exists for this academic year"
    return errors


def course_errors(data, department_id, existing=None):
    errors = {}
    semester = Semester.query.filter_by(id=data.get("semester_id"), department_id=department_id, is_active=True).first()
    if not semester:
        errors["semester_id"] = "Semester must belong to your department"
    if data.get("course_code") and not 2 <= len(data["course_code"].strip()) <= 20:
        errors["course_code"] = "Course code must be 2-20 chars"
    if data.get("course_name") and not 3 <= len(data["course_name"].strip()) <= 150:
        errors["course_name"] = "Course name must be 3-150 chars"
    if "credits" in data and not validate_credits(data.get("credits")):
        errors["credits"] = "Credits must be 1-6"
    staff_user_id = data.get("staff_user_id")
    if staff_user_id:
        staff = User.query.filter_by(id=staff_user_id, role="staff", department_id=department_id, is_active=True).first()
        if not staff:
            errors["staff_user_id"] = "Staff must be active and in your department"
    if data.get("course_code") and data.get("semester_id"):
        query = Course.query.filter_by(department_id=department_id, semester_id=data["semester_id"], course_code=data["course_code"].strip().upper())
        if existing:
            query = query.filter(Course.id != existing.id)
        if query.first():
            errors["course_code"] = "Course code already exists for semester"
    return errors


def student_errors(data, department_id, existing=None):
    errors = {}
    usn = (data.get("usn") or "").strip().upper()
    if usn and not validate_usn(usn):
        errors["usn"] = "USN must be 1-20 uppercase alphanumeric chars"
    if usn:
        query = Student.query.filter_by(usn=usn)
        if existing:
            query = query.filter(Student.id != existing.id)
        if query.first():
            errors["usn"] = "USN already exists"
    if data.get("email"):
        email = data["email"].strip().lower()
        if not validate_email(email):
            errors["email"] = "Invalid email format"
        query = Student.query.filter(func.lower(Student.email) == email)
        if existing:
            query = query.filter(Student.id != existing.id)
        if query.first():
            errors["email"] = "Email already exists"
    if data.get("full_name") and not validate_full_name(data["full_name"]):
        errors["full_name"] = "Full name must be 2-150 chars without edge spaces"
    if not validate_phone(data.get("phone")):
        errors["phone"] = "Phone must be a valid 10-digit Indian mobile"
    if data.get("gender") and data["gender"] not in {"M", "F", "O"}:
        errors["gender"] = "Gender must be M, F, or O"
    dob = data.get("date_of_birth")
    if dob and (not validate_not_future(dob) or not validate_student_age(dob)):
        errors["date_of_birth"] = "DOB must not be future and age must be greater than 14"
    if data.get("semester_id"):
        semester = Semester.query.filter_by(id=data["semester_id"], department_id=department_id, is_active=True).first()
        if not semester:
            errors["semester_id"] = "Semester must belong to your department"
    if data.get("batch_id"):
        batch = Batch.query.join(Semester).filter(Batch.id == data["batch_id"], Semester.department_id == department_id).first()
        if not batch:
            errors["batch_id"] = "Batch must belong to your department"
        elif data.get("semester_id") and batch.semester_id != int(data["semester_id"]):
            errors["batch_id"] = "Batch must belong to the selected semester"
    return errors
