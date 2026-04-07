import { useCallback, useEffect, useMemo, useState } from "react";
import { axiosClient } from "../../api/axiosClient.js";
import { DataTable } from "../../components/common/DataTable.jsx";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";

export default function LabPage() {
  const [rows, setRows] = useState([]);
  const [panel, setPanel] = useState("all");
  const getText = useCallback((t) => `${t.name} ${t.code}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const { data } = await axiosClient.get("/api/v1/labs/tests");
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
    if (panel === "all") return filtered;
    return filtered.filter((t) => t.code?.toLowerCase().startsWith(panel));
  }, [filtered, panel]);

  const columns = [
    { key: "code", header: "Code", accessor: "code" },
    { key: "name", header: "Test", accessor: "name" },
    { key: "desc", header: "Description", accessor: "description" },
  ];

  const exportColumns = [
    { label: "Code", accessor: "code" },
    { label: "Name", accessor: "name" },
    { label: "Description", accessor: "description" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Laboratory</h1>
        <ExportButton rows={scoped} columns={exportColumns} filenameStem="lab-tests" />
      </div>
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <SearchBar value={query} onChange={setQuery} />
        <select
          className="rounded-md border border-slate-200 px-3 py-2 text-sm"
          value={panel}
          onChange={(e) => setPanel(e.target.value)}
        >
          <option value="all">All panels</option>
          <option value="cbc">Codes starting cbc</option>
          <option value="lipid">Codes starting lipid</option>
        </select>
      </div>
      <DataTable columns={columns} rows={scoped} />
    </div>
  );
}
