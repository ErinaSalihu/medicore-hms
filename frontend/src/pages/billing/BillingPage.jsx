import { useCallback, useEffect, useMemo, useState } from "react";
import { axiosClient } from "../../api/axiosClient.js";
import { DataTable } from "../../components/common/DataTable.jsx";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";

export default function BillingPage() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("all");
  const getText = useCallback((i) => `${i.status} ${i.amount}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const { data: patients } = await axiosClient.get("/api/v1/patients", { params: { limit: 50 } });
        const lists = await Promise.all(
          (patients || []).map((p) =>
            axiosClient.get(`/api/v1/billing/patients/${p.id}/invoices`).then((r) => r.data),
          ),
        );
        const merged = lists.flat();
        if (!cancelled) setRows(merged);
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
    return filtered.filter((i) => i.status === status);
  }, [filtered, status]);

  const columns = [
    { key: "patient", header: "Patient", accessor: "patient_id" },
    { key: "amount", header: "Amount", accessor: "amount" },
    { key: "status", header: "Status", accessor: "status" },
  ];

  const exportColumns = [
    { label: "Id", accessor: "id" },
    { label: "PatientId", accessor: "patient_id" },
    { label: "Amount", accessor: "amount" },
    { label: "Status", accessor: "status" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Billing</h1>
        <ExportButton rows={scoped} columns={exportColumns} filenameStem="invoices" />
      </div>
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <SearchBar value={query} onChange={setQuery} />
        <select
          className="rounded-md border border-slate-200 px-3 py-2 text-sm"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          <option value="all">All statuses</option>
          <option value="open">open</option>
          <option value="paid">paid</option>
        </select>
      </div>
      <DataTable columns={columns} rows={scoped} />
    </div>
  );
}
