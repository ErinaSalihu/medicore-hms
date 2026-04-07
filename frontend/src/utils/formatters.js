export function formatDate(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return String(iso);
  }
}

export function toCsv(rows, columns) {
  const header = columns.map((c) => c.label).join(",");
  const lines = rows.map((row) =>
    columns
      .map((c) => {
        const v = typeof c.accessor === "function" ? c.accessor(row) : row[c.accessor];
        const s = v == null ? "" : String(v);
        const escaped = s.includes(",") || s.includes('"') ? `"${s.replace(/"/g, '""')}"` : s;
        return escaped;
      })
      .join(","),
  );
  return [header, ...lines].join("\n");
}

export function downloadBlob(filename, content, mime) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
