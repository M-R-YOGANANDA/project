-- =========================================================
-- COLLEGE ATTENDANCE & IA MANAGEMENT SYSTEM DATABASE
-- MySQL 8.x
-- =========================================================

CREATE DATABASE IF NOT EXISTS college_attendance_system;
USE college_attendance_system;

-- =========================================================
-- TABLE: COLLEGE_SETTINGS
-- =========================================================

CREATE TABLE college_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    college_name VARCHAR(200) NOT NULL,
    address TEXT NULL,
    phone VARCHAR(20) NULL,
    email VARCHAR(100) NULL,
    logo_path VARCHAR(300) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- =========================================================
-- TABLE: DEPARTMENTS
-- =========================================================

CREATE TABLE departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    code VARCHAR(20) NOT NULL UNIQUE,
    hod_user_id INT UNIQUE NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- =========================================================
-- TABLE: USERS
-- =========================================================

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,

    role ENUM('admin', 'hod', 'staff') NOT NULL,

    department_id INT NULL,

    full_name VARCHAR(150) NOT NULL,
    phone VARCHAR(20) NULL,

    is_active TINYINT(1) DEFAULT 1,
    is_first_login TINYINT(1) DEFAULT 1,

    failed_attempts INT DEFAULT 0,
    locked_until DATETIME NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_users_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE SET NULL
);

-- =========================================================
-- ADD HOD FOREIGN KEY TO DEPARTMENTS
-- =========================================================

ALTER TABLE departments
ADD CONSTRAINT fk_departments_hod
FOREIGN KEY (hod_user_id)
REFERENCES users(id)
ON DELETE SET NULL;

-- =========================================================
-- TABLE: SEMESTERS
-- =========================================================

CREATE TABLE semesters (
    id INT AUTO_INCREMENT PRIMARY KEY,

    department_id INT NOT NULL,

    name VARCHAR(50) NOT NULL,
    sem_number INT NOT NULL,
    academic_year VARCHAR(20) NOT NULL,

    is_active TINYINT(1) DEFAULT 1,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_semesters_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_semester_unique
        UNIQUE(department_id, sem_number, academic_year)
);

-- =========================================================
-- TABLE: COURSES
-- =========================================================

CREATE TABLE courses (
    id INT AUTO_INCREMENT PRIMARY KEY,

    department_id INT NOT NULL,
    semester_id INT NOT NULL,

    course_code VARCHAR(20) NOT NULL,
    course_name VARCHAR(150) NOT NULL,

    credits INT DEFAULT 3,

    staff_user_id INT NULL,

    is_active TINYINT(1) DEFAULT 1,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_courses_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_courses_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_courses_staff
        FOREIGN KEY (staff_user_id)
        REFERENCES users(id)
        ON DELETE SET NULL,

    CONSTRAINT uq_course_unique
        UNIQUE(department_id, semester_id, course_code)
);

-- =========================================================
-- TABLE: STUDENTS
-- =========================================================

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,

    usn VARCHAR(20) NOT NULL UNIQUE,

    full_name VARCHAR(150) NOT NULL,

    email VARCHAR(100) NULL UNIQUE,
    phone VARCHAR(20) NULL,

    department_id INT NOT NULL,

    date_of_birth DATE NULL,

    gender ENUM('M', 'F', 'O') NULL,

    is_active TINYINT(1) DEFAULT 1,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_students_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE
);

-- =========================================================
-- TABLE: BATCHES
-- =========================================================

CREATE TABLE batches (
    id INT AUTO_INCREMENT PRIMARY KEY,

    semester_id INT NOT NULL,

    batch_name VARCHAR(50) NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_batches_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_batch_unique
        UNIQUE(semester_id, batch_name)
);

-- =========================================================
-- TABLE: STUDENT_SEMESTER_ENROLLMENT
-- =========================================================

CREATE TABLE student_semester_enrollment (
    id INT AUTO_INCREMENT PRIMARY KEY,

    student_id INT NOT NULL,
    semester_id INT NOT NULL,

    batch_id INT NULL,

    enrolled_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_enrollment_student
        FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_enrollment_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_enrollment_batch
        FOREIGN KEY (batch_id)
        REFERENCES batches(id)
        ON DELETE SET NULL,

    CONSTRAINT uq_student_semester
        UNIQUE(student_id, semester_id)
);

-- =========================================================
-- TABLE: INTERNALS
-- =========================================================

CREATE TABLE internals (
    id INT AUTO_INCREMENT PRIMARY KEY,

    department_id INT NOT NULL,
    semester_id INT NOT NULL,

    name VARCHAR(100) NOT NULL,

    internal_type VARCHAR(50) NOT NULL,

    max_marks DECIMAL(5,2) NOT NULL,

    exam_date DATE NULL,

    is_window_open TINYINT(1) DEFAULT 0,

    is_finalized TINYINT(1) DEFAULT 0,

    created_by INT NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_internals_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_internals_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_internals_created_by
        FOREIGN KEY (created_by)
        REFERENCES users(id)
        ON DELETE CASCADE
);

-- =========================================================
-- TABLE: IA_MARKS
-- =========================================================

CREATE TABLE ia_marks (
    id INT AUTO_INCREMENT PRIMARY KEY,

    internal_id INT NOT NULL,
    student_id INT NOT NULL,

    marks_obtained DECIMAL(5,2) NULL,

    entered_by INT NOT NULL,

    entered_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_ia_marks_internal
        FOREIGN KEY (internal_id)
        REFERENCES internals(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_ia_marks_student
        FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_ia_marks_entered_by
        FOREIGN KEY (entered_by)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_ia_student
        UNIQUE(internal_id, student_id)
);

-- =========================================================
-- TABLE: ATTENDANCE_WINDOWS
-- =========================================================

CREATE TABLE attendance_windows (
    id INT AUTO_INCREMENT PRIMARY KEY,

    course_id INT NOT NULL,
    semester_id INT NOT NULL,

    batch_id INT NULL,

    opened_by INT NOT NULL,

    is_open TINYINT(1) DEFAULT 1,
    is_finalized TINYINT(1) DEFAULT 0,

    window_date DATE NOT NULL,

    opened_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    closed_at DATETIME NULL,

    CONSTRAINT fk_attendance_course
        FOREIGN KEY (course_id)
        REFERENCES courses(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_attendance_semester
        FOREIGN KEY (semester_id)
        REFERENCES semesters(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_attendance_batch
        FOREIGN KEY (batch_id)
        REFERENCES batches(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_attendance_opened_by
        FOREIGN KEY (opened_by)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_attendance_window
        UNIQUE(course_id, semester_id, batch_id, window_date)
);

-- =========================================================
-- TABLE: ATTENDANCE_RECORDS
-- =========================================================

CREATE TABLE attendance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,

    window_id INT NOT NULL,
    student_id INT NOT NULL,

    status ENUM('P', 'A', 'OD', 'ML')
        NOT NULL DEFAULT 'A',

    entered_by INT NOT NULL,

    entered_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_attendance_record_window
        FOREIGN KEY (window_id)
        REFERENCES attendance_windows(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_attendance_record_student
        FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_attendance_record_staff
        FOREIGN KEY (entered_by)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_window_student
        UNIQUE(window_id, student_id)
);

-- =========================================================
-- TABLE: QUESTION_PAPERS
-- =========================================================

CREATE TABLE question_papers (
    id INT AUTO_INCREMENT PRIMARY KEY,

    internal_id INT NOT NULL,

    uploaded_by INT NOT NULL,

    file_path VARCHAR(500) NOT NULL,

    original_name VARCHAR(200) NOT NULL,

    file_size_kb INT NULL,

    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_qp_internal
        FOREIGN KEY (internal_id)
        REFERENCES internals(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_qp_uploaded_by
        FOREIGN KEY (uploaded_by)
        REFERENCES users(id)
        ON DELETE CASCADE
);

-- =========================================================
-- TABLE: TOKEN_BLACKLIST
-- =========================================================

CREATE TABLE token_blacklist (
    id INT AUTO_INCREMENT PRIMARY KEY,

    jti VARCHAR(36) NOT NULL UNIQUE,

    expires_at DATETIME NOT NULL,

    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- INSERT DEFAULT COLLEGE SETTINGS
-- =========================================================

INSERT INTO college_settings (
    college_name,
    address,
    phone,
    email
)
VALUES (
    'Your College Name',
    'College Address',
    '9876543210',
    'college@email.com'
);

-- =========================================================
-- CREATE DEFAULT ADMIN USER
-- =========================================================
-- PASSWORD SHOULD BE HASHED FROM FLASK
-- EXAMPLE PASSWORD: Admin@123
-- =========================================================

INSERT INTO users (
    username,
    email,
    password_hash,
    role,
    full_name,
    is_first_login
)
VALUES (
    'admin',
    'admin@college.com',
    'pbkdf2:sha256:600000$examplehashedpassword',
    'admin',
    'System Administrator',
    0
);

-- =========================================================
-- INDEXES FOR PERFORMANCE
-- =========================================================

CREATE INDEX idx_users_role
ON users(role);

CREATE INDEX idx_students_usn
ON students(usn);

CREATE INDEX idx_courses_semester
ON courses(semester_id);

CREATE INDEX idx_attendance_window_date
ON attendance_windows(window_date);

CREATE INDEX idx_internals_semester
ON internals(semester_id);

CREATE INDEX idx_ia_marks_student
ON ia_marks(student_id);

-- =========================================================
-- END OF DATABASE SCRIPT
-- =========================================================
