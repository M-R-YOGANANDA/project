import React, { useEffect, useState } from "react";
import { admin } from "../api/adminApi";
import { hod } from "../api/hodApi";
import { staff } from "../api/staffApi";
import { useAuth } from "../context/AuthContext.jsx";

const apiByRole = { admin: admin.dashboard, hod: hod.dashboard, staff: staff.dashboard };

export default function Dashboard() {
  const { role } = useAuth();
  const [stats, setStats] = useState({});

  useEffect(() => {
    apiByRole[role]?.().then((response) => setStats(response.data.data)).catch(() => {});
  }, [role]);

  return (
    <div>
      <h2>Dashboard</h2>
      <div className="stats-grid">
        {Object.entries(stats).map(([key, value]) => (
          <div className="stat-card" key={key}>
            <span>{key.replaceAll("_", " ")}</span>
            <strong>{value}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}
