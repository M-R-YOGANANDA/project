from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Department, IAMarks, Internal, Semester, Student, User


def test_ia_marks_model_serializes_decimal():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        department = Department(name="Science", code="SCI")
        user = User(username="hod", email="hod2@test.com", role="hod", full_name="HOD", department=department)
        semester = Semester(department=department, name="1st Sem", sem_number=1, academic_year="2026-27")
        student = Student(usn="USN1", full_name="Learner", department=department)
        internal = Internal(department=department, semester=semester, name="IA 1", internal_type="Test", max_marks=25, created_by=1)
        db.session.add_all([department, user, semester, student, internal])
        db.session.flush()
        mark = IAMarks(internal=internal, student=student, marks_obtained=21.5, entered_by=user.id)
        db.session.add(mark)
        db.session.commit()

        assert IAMarks.query.first().to_dict()["marks_obtained"] == 21.5
