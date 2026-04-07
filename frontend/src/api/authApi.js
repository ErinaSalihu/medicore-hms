import { axiosClient } from "./axiosClient.js";

export async function loginRequest(payload) {
  const { data } = await axiosClient.post("/api/v1/auth/login", payload);
  return data;
}

export async function registerRequest(payload) {
  const { data } = await axiosClient.post("/api/v1/auth/register", payload);
  return data;
}

export async function refreshRequest(refreshToken) {
  const { data } = await axiosClient.post("/api/v1/auth/refresh", {
    refresh_token: refreshToken,
  });
  return data;
}

export async function fetchMe() {
  const { data } = await axiosClient.get("/api/v1/users/me");
  return data;
}
