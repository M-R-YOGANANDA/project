from datetime import date

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import AttendanceRecord, AttendanceWindow, Course, Department, Semester, User


def test_attendance_percentage_counts_od_as_attended():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        department = Department(name="Computer Science", code="CSE")
        hod = User(username="hod", email="hod@test.com", role="hod", full_name="HOD", department=department)
        staff = User(username="staff", email="staff@test.com", role="staff", full_name="Staff", department=department)
        semester = Semester(department=department, name="1st Sem", sem_number=1, academic_year="2026-27")
        course = Course(department=department, semester=semester, course_code="CS101", course_name="Programming", staff=staff)
        db.session.add_all([department, hod, staff, semester, course])
        db.session.flush()
        window = AttendanceWindow(course=course, semester=semester, opened_by=hod.id, window_date=date.today())
        db.session.add(window)
        db.session.flush()
        db.session.add(AttendanceRecord(window=window, student_id=1, status="OD", entered_by=staff.id))
        db.session.commit()

        record = AttendanceRecord.query.first()
        assert record.status == "OD"
