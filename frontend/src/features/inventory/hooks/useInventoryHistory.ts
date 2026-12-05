// Data hook
import { HistoryFilters } from "../types/historyTypes";
import { errorMessage } from "../../../lib/apiErrorr";
import { fetchInventoryHistory, toHistoryRow } from "../api/inventoryHistoryApi";
import { InventoryHistoryRow } from "../types/historyTypes";
import { useState, useEffect } from "react";

export function useInventoryHistory(filters: HistoryFilters, page: number, pageSize = 10) {
    const [rows, setRows] = useState<InventoryHistoryRow[]>([]);
    const [hasNext, setHasNext] = useState(false);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(null);

    fetchInventoryHistory(filters, page, pageSize, controller.signal)
      .then((data) => {
        setHasNext(data.length > pageSize);
        setRows(data.slice(0, pageSize).map(toHistoryRow));
      })
      .catch((e) => {
        if (e?.name !== "AbortError") setError(errorMessage(e));
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, [filters, page, pageSize]);

  return { rows, hasNext, loading, error };
}