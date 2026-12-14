import { useFetch } from "../../../hooks/useFetch";
import { salesApi } from "../api/salesApi";
import type { SalesHistoryQuery } from "../types/historyTypes";

export function useSalesHistory(query: SalesHistoryQuery, page: number, pageSize = 10) {
  const { data, loading, error } = useFetch(
    (signal) => salesApi.list(query, page, pageSize, signal),
    [query, page, pageSize],
  );

  return { rows: data?.rows ?? [], hasNext: data?.hasNext ?? false, loading, error };
}