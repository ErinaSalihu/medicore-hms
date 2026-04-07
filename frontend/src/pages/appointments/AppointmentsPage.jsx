import { useCallback, useEffect, useMemo, useState } from "react";
import { listAppointments } from "../../api/appointmentApi.js";
import { DataTable } from "../../components/common/DataTable.jsx";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";
import { formatDate } from "../../utils/formatters.js";

export default function AppointmentsPage() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("all");
  const getText = useCallback((a) => `${a.status} ${a.id}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await listAppointments({ limit: 200 });
        if (!cancelled) setRows(data);
      } catch {
        if (!cancelled) setRows([]);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const scoped = useMemo(() => {
    if (status === "all") return filtered;
    return filtered.filter((a) => a.status === status);
  }, [filtered, status]);

  const columns = [
    { key: "when", header: "Scheduled", render: (r) => formatDate(r.scheduled_at) },
    { key: "status", header: "Status", accessor: "status" },
    { key: "patient", header: "Patient", accessor: "patient_id" },
    { key: "doctor", header: "Doctor", accessor: "doctor_id" },
  ];

  const exportColumns = [
    { label: "Id", accessor: "id" },
    { label: "ScheduledAt", accessor: "scheduled_at" },
    { label: "Status", accessor: "status" },
    { label: "PatientId", accessor: "patient_id" },
    { label: "DoctorId", accessor: "doctor_id" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Appointments</h1>
        <ExportButton rows={scoped} columns={exportColumns} filenameStem="appointments" />
      </div>
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <SearchBar value={query} onChange={setQuery} placeholder="Search status or id" />
        <select
          className="rounded-md border border-slate-200 px-3 py-2 text-sm"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          <option value="all">All statuses</option>
          <option value="scheduled">scheduled</option>
          <option value="completed">completed</option>
          <option value="cancelled">cancelled</option>
        </select>
      </div>
      <DataTable columns={columns} rows={scoped} />
    </div>
  );
}
