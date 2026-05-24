import re
from datetime import date, datetime
from email.utils import parseaddr


USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,30}$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")
PASSWORD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*]).{8,}$")
ACADEMIC_YEAR_RE = re.compile(r"^\d{4}-\d{2}$")
USN_RE = re.compile(r"^[A-Z0-9]{1,20}$")


def require_fields(data, fields):
    errors = {field: "This field is required" for field in fields if data.get(field) in (None, "")}
    return errors


def validate_password(password):
    return bool(PASSWORD_RE.match(password or ""))


def validate_email(email):
    if not email:
        return False
    parsed = parseaddr(email)[1]
    return "@" in parsed and "." in parsed.rsplit("@", 1)[-1]


def validate_phone(phone):
    return not phone or bool(PHONE_RE.match(str(phone)))


def validate_full_name(full_name):
    value = (full_name or "").strip()
    return 2 <= len(value) <= 150 and value == (full_name or "")


def validate_username(username):
    return bool(USERNAME_RE.match(username or ""))


def validate_semester_number(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return False
    return 1 <= number <= 10


def validate_credits(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return False
    return 1 <= number <= 6


def validate_academic_year(value):
    return bool(ACADEMIC_YEAR_RE.match(value or ""))


def validate_usn(value):
    return bool(USN_RE.match(value or ""))


def validate_not_future(value):
    return value is None or value <= date.today()


def validate_student_age(dob):
    if not dob:
        return True
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age > 14


def normalize_username(username):
    return (username or "").strip().lower()


def parse_iso_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def api_success(data=None, message="OK", status=200, pagination=None):
    payload = {"success": True, "data": data, "message": message}
    if pagination:
        payload["pagination"] = pagination
    return payload, status


def api_error(message, status=400, errors=None):
    payload = {"success": False, "message": message}
    if errors:
        payload["errors"] = errors
    return payload, status
