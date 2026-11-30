import { ArrowLeft, ArrowRight } from "lucide-react";

import { useSearchParams } from "react-router-dom";

export function usePagination<T>(data: T[], pageSize = 10, param = "page") {
  const [searchParams, setSearchParams] = useSearchParams();

  const totalPages = Math.max(1, Math.ceil(data.length / pageSize));

  // Parse and sanitize: "abc", "-5", "2.5" all fall back to page 1
  const raw = Number(searchParams.get(param));
  const page =
    Number.isInteger(raw) && raw >= 1 ? Math.min(raw, totalPages) : 1;

  const start = (page - 1) * pageSize;
  const items = data.slice(start, start + pageSize);

  const goTo = (p: number) => {
    const next = Math.min(Math.max(p, 1), totalPages);
    setSearchParams((prev) => {
      const params = new URLSearchParams(prev); // keeps other params (search, filters)
      if (next === 1)
        params.delete(param); // keeps page 1 URL clean
      else params.set(param, String(next));
      return params;
    });
  };

  return { items, start, page, totalPages, goTo };
}

function getPageRange(current: number, total: number): (number | "...")[] {
  const pages = [...new Set([1, total, current - 1, current, current + 1])]
    .filter((p) => p >= 1 && p <= total)
    .sort((a, b) => a - b);

  const result: (number | "...")[] = [];
  pages.forEach((p, i) => {
    const prev = pages[i - 1];
    if (prev !== undefined) {
      if (p - prev === 2) result.push(prev + 1);
      else if (p - prev > 2) result.push("...");
    }
    result.push(p);
  });
  return result;
}

type TablePaginationProps = {
  page: number;
  totalPages: number;
  onChange: (page: number) => void;
};

export default function TablePagination({
  page,
  totalPages,
  onChange,
}: TablePaginationProps) {
  return (
    <nav
      aria-label="Pagination"
      className="mt-4 flex w-full items-center justify-center gap-1"
    >
      <button
        onClick={() => onChange(page - 1)}
        disabled={page === 1}
        className="flex items-center gap-1 px-3 py-1 rounded-lg text-on-surface hover:bg-surface-container-high disabled:opacity-40 disabled:cursor-not-allowed"
      >
        <ArrowLeft size={16} /> Previous
      </button>

      {getPageRange(page, totalPages).map((p, i) =>
        p === "..." ? (
          <span key={`gap-${i}`} className="px-2 text-on-surface-variant">
            ...
          </span>
        ) : (
          <button
            key={p}
            onClick={() => onChange(p)}
            aria-current={p === page ? "page" : undefined}
            className={`min-w-8 px-2 py-1 rounded-lg ${
              p === page
                ? "bg-primary text-on-primary font-bold"
                : "text-on-surface hover:bg-surface-container-high"
            }`}
          >
            {p}
          </button>
        ),
      )}

      <button
        onClick={() => onChange(page + 1)}
        disabled={page === totalPages}
        className="flex items-center gap-1 px-3 py-1 rounded-lg text-on-surface hover:bg-surface-container-high disabled:opacity-40 disabled:cursor-not-allowed"
      >
        Next <ArrowRight size={16} />
      </button>
    </nav>
  );
}
