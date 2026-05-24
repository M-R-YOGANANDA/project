import React from "react";
import { LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext.jsx";
import { useCollege } from "../../context/CollegeContext.jsx";

export default function Header() {
  const { settings } = useCollege();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login");
  }

  return (
    <header className="app-header">
      <div>
        <h1>{settings.college_name}</h1>
        <p>Attendance & Internal Assessment Management</p>
      </div>
      {user && (
        <div className="header-actions">
          <span className="role-badge">{user.role}</span>
          <span>{user.full_name}</span>
          <button className="icon-button" onClick={handleLogout} title="Logout">
            <LogOut size={18} />
          </button>
        </div>
      )}
    </header>
  );
}
