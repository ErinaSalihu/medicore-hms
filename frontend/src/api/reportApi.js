import { axiosClient } from "./axiosClient.js";

export async function fetchReportSummary() {
  const { data } = await axiosClient.get("/api/v1/reports/summary");
  return data;
}
