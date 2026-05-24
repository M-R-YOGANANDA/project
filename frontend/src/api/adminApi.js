import api from "./axiosInstance";

export const admin = {
  dashboard: () => api.get("/admin/dashboard"),
  departments: () => api.get("/admin/departments"),
  createDepartment: (payload) => api.post("/admin/departments", payload),
  updateDepartment: (id, payload) => api.put(`/admin/departments/${id}`, payload),
  deleteDepartment: (id) => api.delete(`/admin/departments/${id}`),
  hods: () => api.get("/admin/users/hods"),
  staffs: () => api.get("/admin/users/staffs"),
  createHod: (payload) => api.post("/admin/users/hods", payload),
  createStaff: (payload) => api.post("/admin/users/staffs", payload),
  updateHod: (id, payload) => api.put(`/admin/users/hods/${id}`, payload),
  updateStaff: (id, payload) => api.put(`/admin/users/staffs/${id}`, payload),
  deleteHod: (id) => api.delete(`/admin/users/hods/${id}`),
  deleteStaff: (id) => api.delete(`/admin/users/staffs/${id}`),
  resetPassword: (id, payload) => api.post(`/admin/reset-password/${id}`, payload),
};
