from app import create_app
from app.extensions import db
from app.models import CollegeSettings, User


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()
        if not CollegeSettings.query.first():
            db.session.add(
                CollegeSettings(
                    college_name="Your College Name",
                    address="College Address",
                    phone="9876543210",
                    email="college@email.com",
                )
            )
        if not User.query.filter_by(role="admin").first():
            admin = User(
                username="admin",
                email="admin@college.com",
                role="admin",
                full_name="System Administrator",
                is_first_login=False,
            )
            admin.set_password("Admin@1234")
            db.session.add(admin)
        db.session.commit()
        print("Seed complete. Admin login: admin / Admin@1234")


if __name__ == "__main__":
    seed()
