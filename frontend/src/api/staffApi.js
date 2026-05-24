import api from "./axiosInstance";

export const staff = {
  dashboard: () => api.get("/staff/dashboard"),
  openWindows: () => api.get("/staff/attendance/open-windows"),
  attendanceStudents: (id) => api.get(`/staff/attendance/windows/${id}/students`),
  submitAttendance: (id, records) => api.post(`/staff/attendance/windows/${id}/submit`, { records }),
  openInternals: () => api.get("/staff/ia/open-internals"),
  internalStudents: (id) => api.get(`/staff/ia/internals/${id}/students`),
  submitMarks: (id, marks) => api.post(`/staff/ia/internals/${id}/submit`, { marks }),
  qps: () => api.get("/staff/qp"),
  qpDownloadUrl: (id) => `${api.defaults.baseURL}/staff/qp/download/${id}`,
  uploadQp: (formData) => api.post("/staff/qp/upload", formData, { headers: { "Content-Type": "multipart/form-data" } }),
};
