import { useFetch } from "../../../hooks/useFetch";
import { inventoryApi } from "../api/inventoryApi";
import type { HistoryQuery } from "../types/historyTypes";

export function useInventoryHistory(filters: HistoryQuery, page: number, pageSize = 10) {
  const { data, loading, error } = useFetch(
    (signal) => inventoryApi.history(filters, page, pageSize, signal),
    [filters, page, pageSize],
  );

  return { rows: data?.rows ?? [], hasNext: data?.hasNext ?? false, loading, error };
}
