import { ArrowLeft, ArrowRight, Ellipsis } from "lucide-react";
import { getPageRange } from "@/components/pagination/getPageRange";

// Two modes, one component:
//  - client-side lists know the total:      <Pagination page totalPages onPageChange />
//  - server-side lists only know "is there more?": <Pagination page hasNext onPageChange />
type PaginationProps = {
  page: number;
  onPageChange: (page: number) => void;
} & ({ totalPages: number; hasNext?: never } | { hasNext: boolean; totalPages?: never });

const stepButton =
  "disabled:opacity-40 disabled:cursor-not-allowed flex flex-row gap-3 enabled:cursor-pointer enabled:hover:bg-surface-container-high rounded-sm px-2 py-1";

export default function Pagination(props: PaginationProps) {
  const { page, onPageChange, totalPages, hasNext } = props;

  const knowsTotal = totalPages !== undefined;
  const canNext = knowsTotal ? page < totalPages : !!hasNext;

  // Nothing to paginate
  if (page === 1 && !canNext) return null;

  const items = knowsTotal ? getPageRange(page, totalPages) : [page];

  return (
    <nav aria-label="Pagination" className="flex items-center justify-center gap-6">
      <button
        type="button"
        onClick={() => onPageChange(page - 1)}
        disabled={page === 1}
        className={stepButton}
      >
        <ArrowLeft />
        Previous
      </button>

      {items.map((item, i) =>
        item === "ellipsis" ? (
          <Ellipsis key={`e-${i}`} />
        ) : (
          <button
            type="button"
            key={item}
            onClick={() => onPageChange(item)}
            aria-current={item === page ? "page" : undefined}
            className={
              item === page
                ? "rounded-sm bg-primary px-2 text-white-text"
                : "px-2 hover:bg-surface-container rounded-sm enabled:cursor-pointer"
            }
          >
            {item}
          </button>
        ),
      )}

      <button
        type="button"
        onClick={() => onPageChange(page + 1)}
        disabled={!canNext}
        className={stepButton}
      >
        Next
        <ArrowRight />
      </button>
    </nav>
  );
}
