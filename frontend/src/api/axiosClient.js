import axios from "axios";
import { useAuthStore } from "../store/authStore.js";

// full API url in prod; leave blank in dev and vite proxy handles /api
const baseURL = import.meta.env.VITE_API_URL?.replace(/\/$/, "") || "";

export const axiosClient = axios.create({
  baseURL: baseURL || undefined,
  headers: { "Content-Type": "application/json" },
});

let refreshPromise = null;

async function refreshAccessToken() {
  // plain axios so we dont recurse into the 401 interceptor
  const refreshToken = useAuthStore.getState().refreshToken;
  if (!refreshToken) return null;
  const { data } = await axios.post(
    `${baseURL || ""}/api/v1/auth/refresh`,
    { refresh_token: refreshToken },
    { headers: { "Content-Type": "application/json" } },
  );
  useAuthStore.getState().setTokens(data.access_token, data.refresh_token);
  return data.access_token;
}

axiosClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

axiosClient.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config;
    if (!original || original._retry) {
      return Promise.reject(error);
    }
    if (error.response?.status !== 401 || original.url?.includes("/auth/refresh")) {
      return Promise.reject(error);
    }
    original._retry = true;
    try {
      if (!refreshPromise) {
        refreshPromise = refreshAccessToken().finally(() => {
          refreshPromise = null;
        });
      }
      const access = await refreshPromise;
      if (!access) {
        useAuthStore.getState().logout();
        return Promise.reject(error);
      }
      original.headers.Authorization = `Bearer ${access}`;
      return axiosClient(original);
    } catch (e) {
      useAuthStore.getState().logout();
      return Promise.reject(e);
    }
  },
);
