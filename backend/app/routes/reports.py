from flask import Blueprint, request, send_file

from ..models import IAMarks, Internal
from ..routes.hod import shortage_rows
from ..services.report_service import simple_pdf
from ..utils.decorators import hod_department_id, role_required
from ..utils.validators import api_success

reports_bp = Blueprint("reports", __name__)


def topper_rows(internal_id, top_n):
    internal = Internal.query.filter_by(id=internal_id, department_id=hod_department_id()).first_or_404()
    marks = (
        IAMarks.query.filter_by(internal_id=internal.id)
        .order_by(IAMarks.marks_obtained.desc())
        .limit(top_n)
        .all()
    )
    return [
        {
            "rank": index + 1,
            "usn": item.student.usn,
            "name": item.student.full_name,
            "marks_obtained": float(item.marks_obtained),
            "max_marks": float(internal.max_marks),
        }
        for index, item in enumerate(marks)
    ]


@reports_bp.get("/toppers")
@role_required("hod")
def toppers():
    rows = topper_rows(int(request.args["internal_id"]), int(request.args.get("top_n", 10)))
    return api_success(rows)


@reports_bp.get("/shortage-pdf")
@role_required("hod")
def shortage_pdf():
    rows = shortage_rows(int(request.args["course_id"]), int(request.args["semester_id"]), float(request.args.get("threshold", 75)))
    pdf = simple_pdf(
        "Attendance Shortage Report",
        ["USN", "Name", "Percentage", "Classes Held", "Classes Attended"],
        [[row["usn"], row["name"], row["percentage"], row["classes_held"], row["classes_attended"]] for row in rows],
    )
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name="shortage_report.pdf")


@reports_bp.get("/toppers-pdf")
@role_required("hod")
def toppers_pdf():
    rows = topper_rows(int(request.args["internal_id"]), int(request.args.get("top_n", 10)))
    pdf = simple_pdf(
        "Class Toppers Report",
        ["Rank", "USN", "Name", "Marks", "Max"],
        [[row["rank"], row["usn"], row["name"], row["marks_obtained"], row["max_marks"]] for row in rows],
    )
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name="toppers_report.pdf")
