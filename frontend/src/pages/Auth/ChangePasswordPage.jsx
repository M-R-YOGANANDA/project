import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Field } from "../../components/Common.jsx";
import { useAuth } from "../../context/AuthContext.jsx";

export default function ChangePasswordPage() {
  const [form, setForm] = useState({ old_password: "", new_password: "", confirm_password: "" });
  const [error, setError] = useState("");
  const { changePassword, role } = useAuth();
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      await changePassword(form);
      navigate(`/${role}/dashboard`);
    } catch (err) {
      setError(err.response?.data?.message || "Password change failed");
    }
  }

  return (
    <main className="auth-page">
      <form className="auth-panel" onSubmit={submit}>
        <h1>Change Password</h1>
        {error && <div className="error">{error}</div>}
        <Field label="Old password" type="password" value={form.old_password} onChange={(e) => setForm({ ...form, old_password: e.target.value })} />
        <Field label="New password" type="password" value={form.new_password} onChange={(e) => setForm({ ...form, new_password: e.target.value })} />
        <Field label="Confirm password" type="password" value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} />
        <Button>Save</Button>
      </form>
    </main>
  );
}
