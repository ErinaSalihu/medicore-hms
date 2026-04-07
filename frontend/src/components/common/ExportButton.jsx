import { downloadBlob, toCsv } from "../../utils/formatters.js";

export function ExportButton({ rows, columns, filenameStem }) {
  const exportCsv = () => {
    const csv = toCsv(rows, columns);
    downloadBlob(`${filenameStem}.csv`, csv, "text/csv;charset=utf-8;");
  };
  const exportJson = () => {
    const json = JSON.stringify(rows, null, 2);
    downloadBlob(`${filenameStem}.json`, json, "application/json");
  };
  return (
    <div className="flex gap-2">
      <button
        type="button"
        className="rounded-md border border-slate-200 px-3 py-1.5 text-sm"
        onClick={exportCsv}
      >
        Export CSV
      </button>
      <button
        type="button"
        className="rounded-md border border-slate-200 px-3 py-1.5 text-sm"
        onClick={exportJson}
      >
        Export JSON
      </button>
    </div>
  );
}
