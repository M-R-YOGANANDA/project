import React from "react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext.jsx";

const links = {
  admin: [
    ["/admin/dashboard", "Dashboard"],
    ["/admin/settings", "College Settings"],
    ["/admin/departments", "Departments"],
    ["/admin/hods", "HODs"],
    ["/admin/staffs", "Staffs"],
  ],
  hod: [
    ["/hod/dashboard", "Dashboard"],
    ["/hod/staffs", "Staff"],
    ["/hod/semesters", "Semesters"],
    ["/hod/courses", "Courses"],
    ["/hod/students", "Students"],
    ["/hod/batches", "Batches"],
    ["/hod/internals", "Internals"],
    ["/hod/attendance", "Attendance"],
    ["/hod/qp", "Question Papers"],
    ["/hod/reports/shortage", "Shortage"],
    ["/hod/reports/toppers", "Toppers"],
  ],
  staff: [
    ["/staff/dashboard", "Dashboard"],
    ["/staff/attendance", "Attendance"],
    ["/staff/ia", "IA Marks"],
    ["/staff/qp/upload", "Question Papers"],
  ],
};

export default function Sidebar() {
  const { role } = useAuth();
  return (
    <aside className="sidebar">
      {links[role]?.map(([to, label]) => (
        <NavLink key={to} to={to}>
          {label}
        </NavLink>
      ))}
    </aside>
  );
}
