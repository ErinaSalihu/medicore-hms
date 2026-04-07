import { axiosClient } from "./axiosClient.js";

export async function listAppointments(params = {}) {
  const { data } = await axiosClient.get("/api/v1/appointments", { params });
  return data;
}
