# College Attendance & IA Management System

This project implements the SRS dated 24 May 2026 for a Flask + React + MySQL college attendance and internal assessment system.

## Backend

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed.py
python run.py
```

For quick local development without migrations, you can create tables directly from models:

```powershell
python scripts/init_db.py
python seed.py
```

For migration-based setup:

```powershell
flask --app run.py db migrate -m "initial schema"
flask --app run.py db upgrade
python seed.py
```

Configure `backend/.env` before running against XAMPP MySQL:

```env
DATABASE_URL=mysql+pymysql://root:@localhost:3306/college_attendance_system
QP_STORAGE_PATH=C:\qp_storage
CORS_ORIGINS=http://localhost:5173
```

Default seeded admin:

```text
username: admin
password: Admin@1234
```

## Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Set `VITE_API_BASE_URL=http://localhost:5000/api`.

## Implemented SRS Areas

- Admin, HOD, and Staff role-based authentication with JWT.
- First-login password change and admin password reset.
- College settings API and dynamic frontend header branding.
- Department, user, semester, course, student, batch, internal, attendance window, IA marks, QP, and report models.
- HOD CRUD workflows, attendance window management, IA window management, shortage reports, topper reports, QP management, and Excel student import template/upload.
- Staff attendance entry, IA marks entry, QP upload, and own QP download.
- React routes and screens for the SRS page list.

## Notes

The local machine used during generation did not have the Python backend packages installed, and `npm` was not usable because its CLI file was missing. Python syntax compilation passed, but full app runtime and frontend build need dependency installation on the target machine.
