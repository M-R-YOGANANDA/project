import React, { createContext, useContext, useMemo, useState } from "react";
import { changePasswordApi, loginApi, logoutApi } from "../api/authApi";

const AuthContext = createContext(null);

function readStoredUser() {
  try {
    const raw = localStorage.getItem("user");
    if (!raw || raw === "undefined") return null;
    return JSON.parse(raw);
  } catch {
    localStorage.removeItem("user");
    localStorage.removeItem("access_token");
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);

  async function login(credentials) {
    const response = await loginApi(credentials);
    const data = response.data.data;
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));
    setUser(data.user);
    return data;
  }

  async function changePassword(payload) {
    await changePasswordApi(payload);
    const next = { ...user, is_first_login: false };
    localStorage.setItem("user", JSON.stringify(next));
    setUser(next);
  }

  async function logout() {
    await logoutApi().catch(() => {});
    localStorage.removeItem("access_token");
    localStorage.removeItem("user");
    setUser(null);
  }

  const value = useMemo(() => ({ user, role: user?.role, login, logout, changePassword }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
