import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Field } from "../../components/Common.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import { useCollege } from "../../context/CollegeContext.jsx";

export default function LoginPage() {
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const { login } = useAuth();
  const { settings } = useCollege();
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      const data = await login(form);
      navigate(data.is_first_login ? "/change-password" : `/${data.role}/dashboard`);
    } catch (err) {
      setError(err.response?.data?.message || "Login failed");
    }
  }

  return (
    <main className="auth-page">
      <form className="auth-panel" onSubmit={submit}>
        <h1>{settings.college_name}</h1>
        <p>Sign in to continue</p>
        {error && <div className="error">{error}</div>}
        <Field label="Username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
        <Field label="Password" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        <Button>Login</Button>
      </form>
    </main>
  );
}
