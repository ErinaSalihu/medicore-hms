import { useMemo, useState } from "react";

export function useSearch(items, getText) {
  const [query, setQuery] = useState("");
  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter((it) => getText(it).toLowerCase().includes(q));
  }, [items, query, getText]);
  return { query, setQuery, filtered };
}
