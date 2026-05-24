import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { admin } from "./api/adminApi";
import { hod } from "./api/hodApi";
import { staff } from "./api/staffApi";
import Layout from "./components/Layout/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import ChangePasswordPage from "./pages/Auth/ChangePasswordPage.jsx";
import LoginPage from "./pages/Auth/LoginPage.jsx";
import CollegeSettings from "./pages/Admin/CollegeSettings.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ResourcePage from "./pages/ResourcePage.jsx";
import AttendanceEntry from "./pages/Staff/AttendanceEntry.jsx";
import IAMarksEntry from "./pages/Staff/IAMarksEntry.jsx";
import QPUpload from "./pages/Staff/QPUpload.jsx";
import ReportsPage from "./pages/HOD/ReportsPage.jsx";
import StudentTools from "./pages/HOD/StudentTools.jsx";
import WindowActions from "./pages/HOD/WindowActions.jsx";

const text = (name, label = name.replaceAll("_", " ")) => ({ name, label });
const number = (name, label = name.replaceAll("_", " ")) => ({ name, label, type: "number" });
const date = (name, label = name.replaceAll("_", " ")) => ({ name, label, type: "date" });

function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/change-password" element={<ChangePasswordPage />} />

      <Route element={<ProtectedRoute role="admin" />}>
        <Route element={<Layout />}>
          <Route path="/admin/dashboard" element={<Dashboard />} />
          <Route path="/admin/settings" element={<CollegeSettings />} />
          <Route path="/admin/departments" element={<ResourcePage title="Departments" load={admin.departments} create={admin.createDepartment} update={admin.updateDepartment} remove={admin.deleteDepartment} fields={[text("name"), text("code")]} />} />
          <Route path="/admin/hods" element={<ResourcePage title="HODs" load={admin.hods} create={admin.createHod} update={admin.updateHod} remove={admin.deleteHod} fields={[text("full_name"), text("username"), text("email"), text("phone"), number("department_id"), text("default_password")]} />} />
          <Route path="/admin/staffs" element={<ResourcePage title="Staffs" load={admin.staffs} create={admin.createStaff} update={admin.updateStaff} remove={admin.deleteStaff} fields={[text("full_name"), text("username"), text("email"), text("phone"), number("department_id"), text("default_password")]} />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute role="hod" />}>
        <Route element={<Layout />}>
          <Route path="/hod/dashboard" element={<Dashboard />} />
          <Route path="/hod/staffs" element={<ResourcePage title="Staff Management" load={hod.staffs} create={hod.createStaff} update={hod.updateStaff} fields={[text("full_name"), text("username"), text("email"), text("phone"), text("default_password")]} />} />
          <Route path="/hod/semesters" element={<ResourcePage title="Semester Management" load={hod.semesters} create={hod.createSemester} update={hod.updateSemester} remove={hod.deleteSemester} fields={[text("name"), number("sem_number"), text("academic_year")]} />} />
          <Route path="/hod/courses" element={<ResourcePage title="Course Management" load={hod.courses} create={hod.createCourse} update={hod.updateCourse} remove={hod.deleteCourse} fields={[number("semester_id"), text("course_code"), text("course_name"), number("credits"), number("staff_user_id")]} />} />
          <Route path="/hod/students" element={<ResourcePage title="Student Management" load={hod.students} create={hod.createStudent} update={hod.updateStudent} remove={hod.deleteStudent} fields={[text("usn"), text("full_name"), text("email"), text("phone"), number("semester_id"), number("batch_id"), text("gender"), date("date_of_birth")]} actions={(rows, refresh) => <StudentTools refresh={refresh} />} />} />
          <Route path="/hod/batches" element={<ResourcePage title="Batch Management" load={hod.batches} create={hod.createBatch} update={hod.updateBatch} remove={hod.deleteBatch} fields={[number("semester_id"), text("batch_name")]} />} />
          <Route path="/hod/internals" element={<ResourcePage title="Internal Management" load={hod.internals} create={hod.createInternal} update={hod.updateInternal} remove={hod.deleteInternal} fields={[number("semester_id"), text("name"), text("internal_type"), number("max_marks"), date("exam_date")]} actions={(rows, refresh) => <WindowActions rows={rows} refresh={refresh} />} />} />
          <Route path="/hod/attendance" element={<ResourcePage title="Attendance Windows" load={hod.attendanceWindows} create={hod.createAttendanceWindow} fields={[number("course_id"), number("semester_id"), number("batch_id"), date("window_date")]} actions={(rows, refresh) => <WindowActions rows={rows} refresh={refresh} type="attendance" />} />} />
          <Route path="/hod/qp" element={<ResourcePage title="Question Papers" load={hod.qps} actions={(rows, refresh) => <WindowActions rows={rows} refresh={refresh} type="qp" />} />} />
          <Route path="/hod/reports/shortage" element={<ReportsPage type="shortage" />} />
          <Route path="/hod/reports/toppers" element={<ReportsPage type="toppers" />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute role="staff" />}>
        <Route element={<Layout />}>
          <Route path="/staff/dashboard" element={<Dashboard />} />
          <Route path="/staff/attendance" element={<AttendanceEntry />} />
          <Route path="/staff/ia" element={<IAMarksEntry />} />
          <Route path="/staff/qp/upload" element={<QPUpload />} />
        </Route>
      </Route>

      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}

export default App;
