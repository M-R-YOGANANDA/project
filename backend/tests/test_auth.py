from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User


def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        admin = User(username="admin", email="admin@test.com", role="admin", full_name="Admin", is_first_login=False)
        admin.set_password("Admin@1234")
        db.session.add(admin)
        db.session.commit()
    return app.test_client()


def test_login_success():
    response = client().post("/api/auth/login", json={"username": "admin", "password": "Admin@1234"})
    assert response.status_code == 200
    assert response.get_json()["data"]["role"] == "admin"


def test_login_failure():
    response = client().post("/api/auth/login", json={"username": "admin", "password": "bad"})
    assert response.status_code == 401
