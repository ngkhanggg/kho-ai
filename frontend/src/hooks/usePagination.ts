import { useSearchParams } from "react-router-dom";

export default function usePagination<T>(data: T[], pageSize = 10, param = "page") {
  const [searchParams, setSearchParams] = useSearchParams();

//   Derived totalPages from data
  const totalPages = Math.max(1, Math.ceil(data.length / pageSize));

//   Derived page from URL
  const raw = Number(searchParams.get(param));
  const page =
    Number.isInteger(raw) && raw >= 1 ? Math.min(raw, totalPages) : 1;

  const start = (page - 1) * pageSize;
  const items = data.slice(start, start + pageSize);

  const goTo = (p: number) => {
    const next = Math.min(Math.max(p, 1), totalPages);
    setSearchParams((prev) => {
      const params = new URLSearchParams(prev);
      if (next === 1) params.delete(param);
      else params.set(param, String(next));
      return params;
    });
  };

  return { items, start, page, totalPages, goTo };
}