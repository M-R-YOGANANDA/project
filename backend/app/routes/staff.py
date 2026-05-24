from flask import Blueprint, request, send_file

from ..extensions import db
from ..models import (
    AttendanceRecord,
    AttendanceWindow,
    Course,
    IAMarks,
    Internal,
    QuestionPaper,
    Student,
    StudentSemesterEnrollment,
)
from ..services.file_service import save_question_paper
from ..utils.decorators import current_user, role_required
from ..utils.pagination import paginate_query
from ..utils.validators import api_error, api_success

staff_bp = Blueprint("staff", __name__)


def staff_courses_query():
    user = current_user()
    return Course.query.filter_by(staff_user_id=user.id, department_id=user.department_id, is_active=True)


@staff_bp.get("/dashboard")
@role_required("staff")
def dashboard():
    course_ids = [course.id for course in staff_courses_query().all()]
    internal_ids = [internal.id for internal in open_internals_query().all()]
    return api_success(
        {
            "open_attendance_windows": AttendanceWindow.query.filter(AttendanceWindow.course_id.in_(course_ids), AttendanceWindow.is_open.is_(True)).count(),
            "open_ia_windows": len(internal_ids),
            "uploaded_qps": QuestionPaper.query.filter_by(uploaded_by=current_user().id).count(),
        }
    )


def open_internals_query():
    user = current_user()
    semester_ids = [course.semester_id for course in staff_courses_query().all()]
    return Internal.query.filter(Internal.department_id == user.department_id, Internal.semester_id.in_(semester_ids), Internal.is_window_open.is_(True), Internal.is_finalized.is_(False))


@staff_bp.get("/attendance/open-windows")
@role_required("staff")
def open_windows():
    course_ids = [course.id for course in staff_courses_query().all()]
    windows = AttendanceWindow.query.filter(AttendanceWindow.course_id.in_(course_ids), AttendanceWindow.is_open.is_(True), AttendanceWindow.is_finalized.is_(False)).order_by(AttendanceWindow.window_date.desc()).all()
    return api_success([window.to_dict() for window in windows])


def students_for_window(window):
    query = StudentSemesterEnrollment.query.join(Student).filter(Student.department_id == current_user().department_id, StudentSemesterEnrollment.semester_id == window.semester_id)
    if window.batch_id:
        query = query.filter(StudentSemesterEnrollment.batch_id == window.batch_id)
    return [enrollment.student for enrollment in query.order_by(Student.usn).all()]


@staff_bp.get("/attendance/windows/<int:window_id>/students")
@role_required("staff")
def attendance_students(window_id):
    window = AttendanceWindow.query.join(Course).filter(AttendanceWindow.id == window_id, Course.staff_user_id == current_user().id).first_or_404()
    records = {record.student_id: record.status for record in AttendanceRecord.query.filter_by(window_id=window.id).all()}
    return api_success([{**student.to_dict(), "status": records.get(student.id, "A")} for student in students_for_window(window)])


@staff_bp.post("/attendance/windows/<int:window_id>/submit")
@role_required("staff")
def submit_attendance(window_id):
    window = AttendanceWindow.query.join(Course).filter(AttendanceWindow.id == window_id, Course.staff_user_id == current_user().id).first_or_404()
    if not window.is_open or window.is_finalized:
        return api_error("Attendance window is closed", 422)
    valid = {"P", "A", "OD", "ML"}
    for item in (request.get_json() or {}).get("records", []):
        if item.get("status") not in valid:
            return api_error("Invalid attendance status", 400)
        record = AttendanceRecord.query.filter_by(window_id=window.id, student_id=item["student_id"]).first()
        if not record:
            record = AttendanceRecord(window_id=window.id, student_id=item["student_id"], entered_by=current_user().id)
            db.session.add(record)
        record.status = item["status"]
        record.entered_by = current_user().id
    db.session.commit()
    return api_success(message="Attendance submitted")


@staff_bp.get("/attendance/windows/<int:window_id>/view")
@role_required("staff")
def view_attendance(window_id):
    window = AttendanceWindow.query.join(Course).filter(AttendanceWindow.id == window_id, Course.staff_user_id == current_user().id).first_or_404()
    return api_success([record.to_dict() for record in AttendanceRecord.query.filter_by(window_id=window.id).all()])


@staff_bp.get("/ia/open-internals")
@role_required("staff")
def open_internals():
    return api_success([internal.to_dict() for internal in open_internals_query().all()])


@staff_bp.get("/ia/internals/<int:internal_id>/students")
@role_required("staff")
def internal_students(internal_id):
    internal = open_internals_query().filter_by(id=internal_id).first_or_404()
    marks = {mark.student_id: mark.marks_obtained for mark in IAMarks.query.filter_by(internal_id=internal.id).all()}
    enrollments = StudentSemesterEnrollment.query.join(Student).filter(Student.department_id == current_user().department_id, StudentSemesterEnrollment.semester_id == internal.semester_id).order_by(Student.usn).all()
    return api_success([{**enrollment.student.to_dict(), "marks_obtained": float(marks[enrollment.student_id]) if enrollment.student_id in marks else None} for enrollment in enrollments])


@staff_bp.post("/ia/internals/<int:internal_id>/submit")
@role_required("staff")
def submit_marks(internal_id):
    internal = open_internals_query().filter_by(id=internal_id).first_or_404()
    for item in (request.get_json() or {}).get("marks", []):
        value = float(item["marks_obtained"])
        if value < 0 or value > float(internal.max_marks):
            return api_error("Marks must be between 0 and max_marks", 400)
        mark = IAMarks.query.filter_by(internal_id=internal.id, student_id=item["student_id"]).first()
        if not mark:
            mark = IAMarks(internal_id=internal.id, student_id=item["student_id"], entered_by=current_user().id)
            db.session.add(mark)
        mark.marks_obtained = value
        mark.entered_by = current_user().id
    db.session.commit()
    return api_success(message="IA marks submitted")


@staff_bp.get("/ia/internals/<int:internal_id>/view")
@role_required("staff")
def view_marks(internal_id):
    internal = Internal.query.filter_by(id=internal_id, department_id=current_user().department_id).first_or_404()
    return api_success([mark.to_dict() for mark in IAMarks.query.filter_by(internal_id=internal.id).all()])


@staff_bp.get("/qp")
@role_required("staff")
def list_qp():
    query = QuestionPaper.query.filter_by(uploaded_by=current_user().id)
    if request.args.get("internal_id"):
        query = query.filter_by(internal_id=request.args["internal_id"])
    items, meta = paginate_query(query.order_by(QuestionPaper.uploaded_at.desc()), request.args.get("page"), request.args.get("limit"))
    return api_success([item.to_dict() for item in items], pagination=meta)


@staff_bp.get("/qp/download/<int:paper_id>")
@role_required("staff")
def download_own_qp(paper_id):
    paper = QuestionPaper.query.filter_by(id=paper_id, uploaded_by=current_user().id).first_or_404()
    return send_file(paper.file_path, as_attachment=True, download_name=paper.original_name)


@staff_bp.post("/qp/upload")
@role_required("staff")
def upload_qp():
    internal_id = request.form.get("internal_id")
    internal = open_internals_query().filter_by(id=internal_id).first_or_404()
    try:
        path, size_kb = save_question_paper(request.files.get("file"), internal.id)
    except ValueError as exc:
        return api_error(str(exc), 400)
    paper = QuestionPaper(internal_id=internal.id, uploaded_by=current_user().id, file_path=path, original_name=request.files["file"].filename, file_size_kb=size_kb)
    db.session.add(paper)
    db.session.commit()
    return api_success(paper.to_dict(), "Question paper uploaded", 201)
