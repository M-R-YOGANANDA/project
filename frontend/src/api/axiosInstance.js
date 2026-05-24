import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/api",
  withCredentials: true,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401 && !error.config.__retried) {
      error.config.__retried = true;
      const refresh = await api.post("/auth/refresh");
      localStorage.setItem("access_token", refresh.data.data.access_token);
      error.config.headers.Authorization = `Bearer ${refresh.data.data.access_token}`;
      return api(error.config);
    }
    return Promise.reject(error);
  },
);

export default api;
