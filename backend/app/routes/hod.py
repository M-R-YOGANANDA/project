from datetime import date, datetime

from io import BytesIO

from flask import Blueprint, request, send_file
from openpyxl import Workbook

from ..extensions import db
from ..models import (
    AttendanceRecord,
    AttendanceWindow,
    Batch,
    Course,
    Internal,
    QuestionPaper,
    Semester,
    Student,
    StudentSemesterEnrollment,
    User,
)
from ..services.file_service import delete_file
from ..services.excel_service import parse_student_workbook
from ..services.validation_service import course_errors, semester_errors, student_errors, user_errors
from ..utils.decorators import current_user, hod_department_id, role_required
from ..utils.pagination import paginate_query
from ..utils.validators import api_error, api_success, normalize_username, parse_iso_date, require_fields, validate_usn

hod_bp = Blueprint("hod", __name__)


def dept_filter(model):
    return model.query.filter_by(department_id=hod_department_id())


def list_response(query):
    items, meta = paginate_query(query, request.args.get("page"), request.args.get("limit"))
    return api_success([item.to_dict() for item in items], pagination=meta)


@hod_bp.get("/dashboard")
@role_required("hod")
def dashboard():
    dept_id = hod_department_id()
    return api_success(
        {
            "staffs": User.query.filter_by(role="staff", department_id=dept_id, is_active=True).count(),
            "courses": Course.query.filter_by(department_id=dept_id, is_active=True).count(),
            "students": Student.query.filter_by(department_id=dept_id, is_active=True).count(),
            "open_attendance_windows": AttendanceWindow.query.join(Course).filter(Course.department_id == dept_id, AttendanceWindow.is_open.is_(True)).count(),
            "open_ia_windows": Internal.query.filter_by(department_id=dept_id, is_window_open=True).count(),
        }
    )


@hod_bp.get("/staffs")
@role_required("hod")
def list_staffs():
    return list_response(User.query.filter_by(role="staff", department_id=hod_department_id()).order_by(User.full_name))


@hod_bp.post("/staffs")
@role_required("hod")
def create_staff():
    data = request.get_json() or {}
    errors = require_fields(data, ["username", "email", "full_name", "default_password"])
    errors.update(user_errors({**data, "department_id": hod_department_id()}, "staff"))
    if errors:
        return api_error("Validation failed", 400, errors)
    user = User(
        username=normalize_username(data["username"]),
        email=data["email"].strip().lower(),
        role="staff",
        department_id=hod_department_id(),
        full_name=data["full_name"].strip(),
        phone=data.get("phone"),
        is_first_login=True,
    )
    user.set_password(data["default_password"])
    db.session.add(user)
    db.session.commit()
    return api_success(user.to_dict(), "Staff created", 201)


@hod_bp.put("/staffs/<int:user_id>")
@role_required("hod")
def update_staff(user_id):
    user = User.query.filter_by(id=user_id, role="staff", department_id=hod_department_id()).first_or_404()
    data = request.get_json() or {}
    merged = {**user.to_dict(), **data, "department_id": hod_department_id()}
    errors = user_errors(merged, "staff", user)
    if errors:
        return api_error("Validation failed", 400, errors)
    for field in ("email", "full_name", "phone", "is_active"):
        if field in data:
            setattr(user, field, data[field])
    db.session.commit()
    return api_success(user.to_dict(), "Staff updated")


@hod_bp.route("/semesters", methods=["GET", "POST"])
@role_required("hod")
def semesters():
    if request.method == "GET":
        return list_response(dept_filter(Semester).order_by(Semester.sem_number))
    data = request.get_json() or {}
    errors = require_fields(data, ["name", "sem_number", "academic_year"])
    errors.update(semester_errors(data, hod_department_id()))
    if errors:
        return api_error("Validation failed", 400, errors)
    semester = Semester(department_id=hod_department_id(), name=data["name"], sem_number=data["sem_number"], academic_year=data["academic_year"])
    db.session.add(semester)
    db.session.commit()
    return api_success(semester.to_dict(), "Semester created", 201)


@hod_bp.route("/semesters/<int:item_id>", methods=["PUT", "DELETE"])
@role_required("hod")
def semester_detail(item_id):
    semester = Semester.query.filter_by(id=item_id, department_id=hod_department_id()).first_or_404()
    if request.method == "DELETE":
        semester.is_active = False
        db.session.commit()
        return "", 204
    data = request.get_json() or {}
    merged = {**semester.to_dict(), **data}
    errors = semester_errors(merged, hod_department_id(), semester)
    if errors:
        return api_error("Validation failed", 400, errors)
    for field in ("name", "sem_number", "academic_year", "is_active"):
        if field in data:
            setattr(semester, field, data[field])
    db.session.commit()
    return api_success(semester.to_dict(), "Semester updated")


@hod_bp.route("/courses", methods=["GET", "POST"])
@role_required("hod")
def courses():
    if request.method == "GET":
        query = dept_filter(Course)
        if request.args.get("semester_id"):
            query = query.filter_by(semester_id=request.args["semester_id"])
        return list_response(query.order_by(Course.course_code))
    data = request.get_json() or {}
    errors = require_fields(data, ["semester_id", "course_code", "course_name"])
    errors.update(course_errors(data, hod_department_id()))
    if errors:
        return api_error("Validation failed", 400, errors)
    course = Course(
        department_id=hod_department_id(),
        semester_id=data["semester_id"],
        course_code=data["course_code"].strip().upper(),
        course_name=data["course_name"].strip(),
        credits=data.get("credits", 3),
        staff_user_id=data.get("staff_user_id"),
    )
    db.session.add(course)
    db.session.commit()
    return api_success(course.to_dict(), "Course created", 201)


@hod_bp.route("/courses/<int:item_id>", methods=["PUT", "DELETE"])
@role_required("hod")
def course_detail(item_id):
    course = Course.query.filter_by(id=item_id, department_id=hod_department_id()).first_or_404()
    if request.method == "DELETE":
        course.is_active = False
        db.session.commit()
        return "", 204
    data = request.get_json() or {}
    merged = {**course.to_dict(), **data}
    errors = course_errors(merged, hod_department_id(), course)
    if errors:
        return api_error("Validation failed", 400, errors)
    for field in ("semester_id", "course_code", "course_name", "credits", "staff_user_id", "is_active"):
        if field in data:
            setattr(course, field, data[field])
    db.session.commit()
    return api_success(course.to_dict(), "Course updated")


@hod_bp.route("/students", methods=["GET", "POST"])
@role_required("hod")
def students():
    if request.method == "GET":
        semester_id = request.args.get("semester_id")
        if semester_id:
            query = StudentSemesterEnrollment.query.join(Student).filter(Student.department_id == hod_department_id(), StudentSemesterEnrollment.semester_id == semester_id)
            if request.args.get("batch_id"):
                query = query.filter(StudentSemesterEnrollment.batch_id == request.args["batch_id"])
            items, meta = paginate_query(query.order_by(Student.usn), request.args.get("page"), request.args.get("limit"))
            return api_success([item.to_dict() for item in items], pagination=meta)
        return list_response(dept_filter(Student).order_by(Student.usn))
    data = request.get_json() or {}
    errors = require_fields(data, ["usn", "full_name", "semester_id"])
    try:
        data["date_of_birth"] = parse_iso_date(data.get("date_of_birth"))
    except ValueError:
        errors["date_of_birth"] = "Use YYYY-MM-DD"
    errors.update(student_errors(data, hod_department_id()))
    if errors:
        return api_error("Validation failed", 400, errors)
    student = Student(
        usn=data["usn"].strip().upper(),
        full_name=data["full_name"].strip(),
        email=(data.get("email") or None),
        phone=data.get("phone"),
        department_id=hod_department_id(),
        date_of_birth=data.get("date_of_birth"),
        gender=data.get("gender"),
    )
    db.session.add(student)
    db.session.flush()
    db.session.add(StudentSemesterEnrollment(student_id=student.id, semester_id=data["semester_id"], batch_id=data.get("batch_id")))
    db.session.commit()
    return api_success(student.to_dict(), "Student created", 201)


@hod_bp.route("/students/<int:item_id>", methods=["PUT", "DELETE"])
@role_required("hod")
def student_detail(item_id):
    student = Student.query.filter_by(id=item_id, department_id=hod_department_id()).first_or_404()
    if request.method == "DELETE":
        student.is_active = False
        db.session.commit()
        return "", 204
    data = request.get_json() or {}
    merged = {**student.to_dict(), **data}
    if "date_of_birth" in data:
        try:
            merged["date_of_birth"] = parse_iso_date(data["date_of_birth"])
        except ValueError:
            return api_error("Validation failed", 400, {"date_of_birth": "Use YYYY-MM-DD"})
    errors = student_errors(merged, hod_department_id(), student)
    if errors:
        return api_error("Validation failed", 400, errors)
    for field in ("full_name", "email", "phone", "gender", "is_active"):
        if field in data:
            setattr(student, field, data[field])
    if "date_of_birth" in data:
        student.date_of_birth = merged["date_of_birth"]
    db.session.commit()
    return api_success(student.to_dict(), "Student updated")


@hod_bp.post("/students/bulk-upload")
@role_required("hod")
def bulk_upload_students():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".xlsx"):
        return api_error("Excel .xlsx file is required", 400)
    try:
        rows = parse_student_workbook(file)
    except ValueError as exc:
        return api_error(str(exc), 400)
    created = 0
    updated = 0
    skipped = []
    seen = set()
    for row in rows:
        usn = str(row["USN"]).strip().upper()
        if usn in seen:
            skipped.append({"usn": usn, "reason": "Duplicate in file"})
            continue
        seen.add(usn)
        semester_id = int(row["Semester"])
        semester = Semester.query.filter_by(id=semester_id, department_id=hod_department_id(), is_active=True).first()
        if not semester:
            skipped.append({"usn": usn, "reason": "Semester does not belong to your department"})
            continue
        if not validate_usn(usn):
            skipped.append({"usn": usn, "reason": "Invalid USN"})
            continue
        student = Student.query.filter_by(usn=usn).first()
        if student:
            if student.department_id != hod_department_id():
                skipped.append({"usn": usn, "reason": "Student belongs to another department"})
                continue
            student.full_name = str(row["Name"]).strip()
            student.email = row.get("Email") or None
            student.phone = row.get("Phone")
            updated += 1
        else:
            student = Student(usn=usn, full_name=str(row["Name"]).strip(), email=row.get("Email") or None, phone=row.get("Phone"), department_id=hod_department_id())
            db.session.add(student)
            db.session.flush()
            created += 1
        enrollment = StudentSemesterEnrollment.query.filter_by(student_id=student.id, semester_id=semester_id).first()
        if not enrollment:
            enrollment = StudentSemesterEnrollment(student_id=student.id, semester_id=semester_id)
            db.session.add(enrollment)
        if row.get("Batch"):
            batch = Batch.query.filter_by(semester_id=semester_id, batch_name=str(row["Batch"]).strip()).first()
            if not batch:
                batch = Batch(semester_id=semester_id, batch_name=str(row["Batch"]).strip())
                db.session.add(batch)
                db.session.flush()
            enrollment.batch_id = batch.id
    db.session.commit()
    return api_success({"created": created, "updated": updated, "skipped": skipped}, "Bulk upload processed")


@hod_bp.get("/students/template")
@role_required("hod")
def student_template():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Students"
    sheet.append(["USN", "Name", "Email", "Phone", "Semester", "Batch"])
    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="student_import_template.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@hod_bp.route("/batches", methods=["GET", "POST"])
@role_required("hod")
def batches():
    if request.method == "GET":
        query = Batch.query.join(Semester).filter(Semester.department_id == hod_department_id())
        if request.args.get("semester_id"):
            query = query.filter(Batch.semester_id == request.args["semester_id"])
        return list_response(query.order_by(Batch.batch_name))
    data = request.get_json() or {}
    semester = Semester.query.filter_by(id=data.get("semester_id"), department_id=hod_department_id(), is_active=True).first()
    if not semester:
        return api_error("Validation failed", 400, {"semester_id": "Semester must belong to your department"})
    if not data.get("batch_name") or len(data["batch_name"].strip()) > 50:
        return api_error("Validation failed", 400, {"batch_name": "Batch name is required and must be <= 50 chars"})
    batch = Batch(semester_id=data["semester_id"], batch_name=data["batch_name"].strip())
    db.session.add(batch)
    db.session.commit()
    return api_success(batch.to_dict(), "Batch created", 201)


@hod_bp.route("/batches/<int:batch_id>", methods=["PUT", "DELETE"])
@role_required("hod")
def batch_detail(batch_id):
    batch = Batch.query.join(Semester).filter(Batch.id == batch_id, Semester.department_id == hod_department_id()).first_or_404()
    if request.method == "DELETE":
        assigned = StudentSemesterEnrollment.query.filter_by(batch_id=batch.id).count()
        if assigned:
            return api_error("Cannot delete batch while students are assigned", 422)
        db.session.delete(batch)
        db.session.commit()
        return "", 204
    data = request.get_json() or {}
    if "batch_name" in data:
        batch.batch_name = data["batch_name"].strip()
    db.session.commit()
    return api_success(batch.to_dict(), "Batch updated")


@hod_bp.post("/batches/<int:batch_id>/assign")
@role_required("hod")
def assign_batch(batch_id):
    batch = Batch.query.join(Semester).filter(Batch.id == batch_id, Semester.department_id == hod_department_id()).first_or_404()
    student_ids = (request.get_json() or {}).get("student_ids", [])
    valid_ids = {
        item.student_id
        for item in StudentSemesterEnrollment.query.join(Student).filter(
            Student.department_id == hod_department_id(),
            StudentSemesterEnrollment.semester_id == batch.semester_id,
            StudentSemesterEnrollment.student_id.in_(student_ids),
        )
    }
    invalid_ids = sorted(set(student_ids) - valid_ids)
    if invalid_ids:
        return api_error("Students must be enrolled in the batch semester", 422, {"student_ids": invalid_ids})
    StudentSemesterEnrollment.query.filter(StudentSemesterEnrollment.semester_id == batch.semester_id, StudentSemesterEnrollment.student_id.in_(student_ids)).update({"batch_id": batch.id}, synchronize_session=False)
    db.session.commit()
    return api_success(batch.to_dict(), "Students assigned")


@hod_bp.route("/internals", methods=["GET", "POST"])
@role_required("hod")
def internals():
    if request.method == "GET":
        query = dept_filter(Internal)
        if request.args.get("semester_id"):
            query = query.filter_by(semester_id=request.args["semester_id"])
        return list_response(query.order_by(Internal.exam_date.desc()))
    data = request.get_json() or {}
    errors = require_fields(data, ["semester_id", "name", "internal_type", "max_marks"])
    semester = Semester.query.filter_by(id=data.get("semester_id"), department_id=hod_department_id(), is_active=True).first()
    if not semester:
        errors["semester_id"] = "Semester must belong to your department"
    try:
        max_marks = float(data.get("max_marks", 0))
        if max_marks <= 0:
            errors["max_marks"] = "Max marks must be positive"
    except (TypeError, ValueError):
        errors["max_marks"] = "Max marks must be numeric"
    try:
        exam_date = parse_iso_date(data.get("exam_date"))
    except ValueError:
        errors["exam_date"] = "Use YYYY-MM-DD"
        exam_date = None
    if errors:
        return api_error("Validation failed", 400, errors)
    internal = Internal(
        department_id=hod_department_id(),
        semester_id=data["semester_id"],
        name=data["name"],
        internal_type=data["internal_type"],
        max_marks=data["max_marks"],
        exam_date=exam_date,
        created_by=current_user().id,
    )
    db.session.add(internal)
    db.session.commit()
    return api_success(internal.to_dict(), "Internal created", 201)


@hod_bp.route("/internals/<int:internal_id>", methods=["PUT", "DELETE"])
@role_required("hod")
def internal_detail(internal_id):
    internal = Internal.query.filter_by(id=internal_id, department_id=hod_department_id()).first_or_404()
    if internal.is_finalized:
        return api_error("Internal is finalized", 422)
    if request.method == "DELETE":
        db.session.delete(internal)
        db.session.commit()
        return "", 204
    data = request.get_json() or {}
    if "max_marks" in data:
        try:
            if float(data["max_marks"]) <= 0:
                return api_error("Validation failed", 400, {"max_marks": "Max marks must be positive"})
        except (TypeError, ValueError):
            return api_error("Validation failed", 400, {"max_marks": "Max marks must be numeric"})
    for field in ("name", "internal_type", "max_marks"):
        if field in data:
            setattr(internal, field, data[field])
    if "exam_date" in data:
        internal.exam_date = parse_iso_date(data["exam_date"])
    db.session.commit()
    return api_success(internal.to_dict(), "Internal updated")


@hod_bp.post("/internals/<int:internal_id>/open-window")
@role_required("hod")
def open_internal(internal_id):
    internal = Internal.query.filter_by(id=internal_id, department_id=hod_department_id()).first_or_404()
    if internal.is_finalized:
        return api_error("Internal is finalized", 422)
    internal.is_window_open = True
    db.session.commit()
    return api_success(internal.to_dict(), "IA window opened")


@hod_bp.post("/internals/<int:internal_id>/close-window")
@role_required("hod")
def close_internal(internal_id):
    internal = Internal.query.filter_by(id=internal_id, department_id=hod_department_id()).first_or_404()
    internal.is_window_open = False
    db.session.commit()
    return api_success(internal.to_dict(), "IA window closed")


@hod_bp.post("/internals/<int:internal_id>/finalize")
@role_required("hod")
def finalize_internal(internal_id):
    internal = Internal.query.filter_by(id=internal_id, department_id=hod_department_id()).first_or_404()
    internal.is_finalized = True
    internal.is_window_open = False
    db.session.commit()
    return api_success(internal.to_dict(), "IA finalized")


@hod_bp.route("/attendance/windows", methods=["GET", "POST"])
@role_required("hod")
def attendance_windows():
    if request.method == "GET":
        query = AttendanceWindow.query.join(Course).filter(Course.department_id == hod_department_id())
        return list_response(query.order_by(AttendanceWindow.window_date.desc()))
    data = request.get_json() or {}
    errors = require_fields(data, ["course_id", "semester_id", "window_date"])
    course = Course.query.filter_by(id=data.get("course_id"), department_id=hod_department_id(), is_active=True).first()
    semester = Semester.query.filter_by(id=data.get("semester_id"), department_id=hod_department_id(), is_active=True).first()
    if not course:
        errors["course_id"] = "Course must belong to your department"
    if not semester:
        errors["semester_id"] = "Semester must belong to your department"
    elif course and course.semester_id != semester.id:
        errors["semester_id"] = "Semester must match the selected course"
    if data.get("batch_id"):
        batch = Batch.query.filter_by(id=data["batch_id"], semester_id=data.get("semester_id")).first()
        if not batch:
            errors["batch_id"] = "Batch must belong to the selected semester"
    try:
        window_date = parse_iso_date(data.get("window_date"))
    except ValueError:
        errors["window_date"] = "Use YYYY-MM-DD"
        window_date = None
    if window_date and window_date > date.today():
        return api_error("window_date cannot be in the future", 400)
    if errors:
        return api_error("Validation failed", 400, errors)
    window = AttendanceWindow(
        course_id=data["course_id"],
        semester_id=data["semester_id"],
        batch_id=data.get("batch_id"),
        window_date=window_date,
        opened_by=current_user().id,
    )
    db.session.add(window)
    db.session.commit()
    return api_success(window.to_dict(), "Attendance window opened", 201)


@hod_bp.post("/attendance/windows/<int:window_id>/close")
@role_required("hod")
def close_attendance_window(window_id):
    window = AttendanceWindow.query.join(Course).filter(AttendanceWindow.id == window_id, Course.department_id == hod_department_id()).first_or_404()
    window.is_open = False
    window.closed_at = datetime.utcnow()
    db.session.commit()
    return api_success(window.to_dict(), "Attendance window closed")


@hod_bp.post("/attendance/windows/<int:window_id>/finalize")
@role_required("hod")
def finalize_attendance_window(window_id):
    window = AttendanceWindow.query.join(Course).filter(AttendanceWindow.id == window_id, Course.department_id == hod_department_id()).first_or_404()
    window.is_finalized = True
    window.is_open = False
    db.session.commit()
    return api_success(window.to_dict(), "Attendance finalized")


@hod_bp.get("/attendance/summary/<int:course_id>")
@role_required("hod")
def attendance_summary(course_id):
    semester_id = request.args.get("semester_id", type=int)
    threshold = request.args.get("threshold", default=0, type=float)
    rows = shortage_rows(course_id, semester_id, threshold)
    return api_success(rows)


def shortage_rows(course_id, semester_id, threshold):
    enrollments = StudentSemesterEnrollment.query.join(Student).filter(Student.department_id == hod_department_id(), StudentSemesterEnrollment.semester_id == semester_id).all()
    windows = AttendanceWindow.query.filter_by(course_id=course_id, semester_id=semester_id).all()
    window_ids = [window.id for window in windows]
    rows = []
    for enrollment in enrollments:
        records = AttendanceRecord.query.filter(AttendanceRecord.window_id.in_(window_ids), AttendanceRecord.student_id == enrollment.student_id).all()
        total = len(windows)
        attended = sum(1 for record in records if record.status in {"P", "OD"})
        percentage = round((attended / total * 100) if total else 0, 2)
        if percentage < threshold:
            rows.append({"usn": enrollment.student.usn, "name": enrollment.student.full_name, "percentage": percentage, "classes_held": total, "classes_attended": attended})
    return rows


@hod_bp.get("/attendance/shortage")
@role_required("hod")
def shortage():
    rows = shortage_rows(int(request.args["course_id"]), int(request.args["semester_id"]), float(request.args.get("threshold", 75)))
    return api_success(rows)


@hod_bp.get("/qp")
@role_required("hod")
def question_papers():
    query = QuestionPaper.query.join(Internal).filter(Internal.department_id == hod_department_id())
    if request.args.get("internal_id"):
        query = query.filter(QuestionPaper.internal_id == request.args["internal_id"])
    return list_response(query.order_by(QuestionPaper.uploaded_at.desc()))


@hod_bp.get("/qp/<int:paper_id>/download")
@role_required("hod")
def download_qp(paper_id):
    paper = QuestionPaper.query.join(Internal).filter(QuestionPaper.id == paper_id, Internal.department_id == hod_department_id()).first_or_404()
    return send_file(paper.file_path, as_attachment=True, download_name=paper.original_name)


@hod_bp.delete("/qp/<int:paper_id>")
@role_required("hod")
def delete_qp(paper_id):
    paper = QuestionPaper.query.join(Internal).filter(QuestionPaper.id == paper_id, Internal.department_id == hod_department_id()).first_or_404()
    delete_file(paper.file_path)
    db.session.delete(paper)
    db.session.commit()
    return "", 204
