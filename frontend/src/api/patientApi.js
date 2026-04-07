import { axiosClient } from "./axiosClient.js";

export async function listPatients(params = {}) {
  const { data } = await axiosClient.get("/api/v1/patients", { params });
  return data;
}

export async function getPatient(id) {
  const { data } = await axiosClient.get(`/api/v1/patients/${id}`);
  return data;
}
