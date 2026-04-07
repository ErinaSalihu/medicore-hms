import { useCallback, useEffect, useMemo, useState } from "react";
import { listDepartments, listDoctors } from "../../api/doctorApi.js";
import { DataTable } from "../../components/common/DataTable.jsx";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";

export default function DoctorsPage() {
  const [rows, setRows] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [deptFilter, setDeptFilter] = useState("");
  const getText = useCallback((d) => `${d.display_name} ${d.license_number}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [docs, deps] = await Promise.all([listDoctors(), listDepartments()]);
        if (!cancelled) {
          setRows(docs);
          setDepartments(deps);
        }
      } catch {
        if (!cancelled) {
          setRows([]);
          setDepartments([]);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const scoped = useMemo(() => {
    if (!deptFilter) return filtered;
    return filtered.filter((d) => d.department_id === deptFilter);
  }, [filtered, deptFilter]);

  const columns = [
    { key: "name", header: "Name", accessor: "display_name" },
    { key: "license", header: "License", accessor: "license_number" },
    { key: "dept", header: "Department", render: (r) => departments.find((d) => d.id === r.department_id)?.name || "—" },
  ];

  const exportColumns = [
    { label: "Name", accessor: "display_name" },
    { label: "License", accessor: "license_number" },
    { label: "DepartmentId", accessor: "department_id" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Doctors</h1>
        <ExportButton rows={scoped} columns={exportColumns} filenameStem="doctors" />
      </div>
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <SearchBar value={query} onChange={setQuery} />
        <select
          className="rounded-md border border-slate-200 px-3 py-2 text-sm"
          value={deptFilter}
          onChange={(e) => setDeptFilter(e.target.value)}
        >
          <option value="">All departments</option>
          {departments.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
      </div>
      <DataTable columns={columns} rows={scoped} />
    </div>
  );
}
