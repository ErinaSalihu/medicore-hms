import { axiosClient } from "./axiosClient.js";

export async function listDoctors(params = {}) {
  const { data } = await axiosClient.get("/api/v1/doctors", { params });
  return data;
}

export async function listDepartments() {
  const { data } = await axiosClient.get("/api/v1/doctors/departments");
  return data;
}
