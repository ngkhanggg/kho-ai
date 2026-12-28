import { usePageParam } from "@/hooks/usePageParam";

// Client-side pagination: the whole list is in memory, we show one slice of it.
// (For server-side pagination, use usePageParam directly - see useInventoryHistory.)
export function usePagination<T>(data: T[], pageSize = 10) {
  const { page: requested, goTo } = usePageParam();

  const totalPages = Math.max(1, Math.ceil(data.length / pageSize));
  const page = Math.min(requested, totalPages);
  const items = data.slice((page - 1) * pageSize, page * pageSize);

  return { items, page, totalPages, goTo };
}
