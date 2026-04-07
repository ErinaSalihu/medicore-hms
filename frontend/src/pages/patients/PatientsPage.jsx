import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { listPatients } from "../../api/patientApi.js";
import { DataTable } from "../../components/common/DataTable.jsx";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";

export default function PatientsPage() {
  const [rows, setRows] = useState([]);
  const [statusFilter, setStatusFilter] = useState("all");
  const getText = useCallback((p) => `${p.first_name} ${p.last_name} ${p.medical_record_number} ${p.email || ""}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await listPatients({ limit: 500 });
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
    if (statusFilter === "with_email") return filtered.filter((p) => !!p.email);
    return filtered;
  }, [filtered, statusFilter]);

  const columns = [
    { key: "mrn", header: "MRN", accessor: "medical_record_number" },
    { key: "name", header: "Name", render: (r) => `${r.first_name} ${r.last_name}` },
    { key: "dob", header: "DOB", accessor: "date_of_birth" },
    {
      key: "actions",
      header: "",
      render: (r) => (
        <Link className="text-brand-700" to={`/patients/${r.id}`}>
          View
        </Link>
      ),
    },
  ];

  const exportColumns = [
    { label: "MRN", accessor: "medical_record_number" },
    { label: "First", accessor: "first_name" },
    { label: "Last", accessor: "last_name" },
    { label: "DOB", accessor: "date_of_birth" },
    { label: "Email", accessor: "email" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Patients</h1>
        <ExportButton rows={scoped} columns={exportColumns} filenameStem="patients" />
      </div>
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <SearchBar value={query} onChange={setQuery} placeholder="Search name, MRN, or email" />
        <select
          className="rounded-md border border-slate-200 px-3 py-2 text-sm"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="all">All patients</option>
          <option value="with_email">With email on file</option>
        </select>
      </div>
      <DataTable columns={columns} rows={scoped} />
    </div>
  );
}
