import api from "./axiosInstance";

export const loginApi = (payload) => api.post("/auth/login", payload);
export const changePasswordApi = (payload) => api.post("/auth/change-password", payload);
export const logoutApi = () => api.post("/auth/logout");
