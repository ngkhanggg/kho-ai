import { useFetch } from "../../../hooks/useFetch";
import { salesApi } from "../api/salesApi";

export function useSaleDetail(saleId: number) {
  const { data, loading, error } = useFetch(
    (signal) => salesApi.get(saleId, signal),
    [saleId],
  );

  const sale = data && data.id === saleId ? data : null;

  return { sale, loading, error };
}