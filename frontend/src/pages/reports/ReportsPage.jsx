import { useCallback, useEffect, useMemo, useState } from "react";
import { fetchReportSummary } from "../../api/reportApi.js";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { SearchBar } from "../../components/common/SearchBar.jsx";
import { useSearch } from "../../hooks/useSearch.js";

export default function ReportsPage() {
  const [summary, setSummary] = useState(null);
  const rows = useMemo(
    () => (summary ? Object.entries(summary).map(([metric, value]) => ({ metric, value })) : []),
    [summary],
  );
  const getText = useCallback((r) => `${r.metric} ${r.value}`, []);
  const { query, setQuery, filtered } = useSearch(rows, getText);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await fetchReportSummary();
        if (!cancelled) setSummary(data);
      } catch {
        if (!cancelled) setSummary(null);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const exportColumns = [
    { label: "Metric", accessor: "metric" },
    { label: "Value", accessor: "value" },
  ];

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <h1 className="text-2xl font-bold text-slate-900">Reports</h1>
        <ExportButton rows={filtered} columns={exportColumns} filenameStem="report-summary" />
      </div>
      <SearchBar value={query} onChange={setQuery} placeholder="Filter metrics" />
      <ul className="rounded-lg border border-slate-200 bg-white p-4 text-sm">
        {filtered.map((r) => (
          <li key={r.metric} className="flex justify-between border-b border-slate-100 py-2 last:border-0">
            <span className="text-slate-600">{r.metric}</span>
            <span className="font-semibold text-slate-900">{r.value}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
