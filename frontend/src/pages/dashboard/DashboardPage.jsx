import { useEffect, useState } from "react";
import { fetchReportSummary } from "../../api/reportApi.js";
import { formatDate } from "../../utils/formatters.js";

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await fetchReportSummary();
        if (!cancelled) setSummary(data);
      } catch (e) {
        if (!cancelled) setErr("Unable to load summary");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
      <p className="text-sm text-slate-600">Snapshot refreshed at {formatDate(new Date().toISOString())}</p>
      {err ? <p className="text-sm text-amber-700">{err}</p> : null}
      {summary ? (
        <div className="grid gap-4 sm:grid-cols-3">
          {Object.entries(summary).map(([k, v]) => (
            <div key={k} className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs uppercase text-slate-500">{k}</div>
              <div className="text-2xl font-semibold text-slate-900">{v}</div>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}
