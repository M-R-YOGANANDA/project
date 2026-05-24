import api from "./axiosInstance";

export const getCollegeSettings = () => api.get("/college/settings");
export const updateCollegeSettings = (payload) => api.put("/college/settings", payload);
