import { getPageRange } from "./getPageRange";
import { ArrowLeft, ArrowRight, Ellipsis } from "lucide-react";

type PaginationProps = {
    page: number
    totalPages: number
    onPageChange: (page: number) => void
}

export default function Pagination({ page, totalPages, onPageChange }: PaginationProps) {
    if (totalPages <= 1) return null;
    const items = getPageRange(page, totalPages);

    return (
        <nav aria-label="Pagination" className="flex items-center justify-center gap-6">
            <button
            type="button"
            onClick={() => onPageChange(page - 1)}
            disabled={page===1}
            className="disabled:opacity-40 disabled:cursor-not-allowed flex flex-row  gap-3 enabled:cursor-pointer enabled:hover:bg-surface-container-high rounded-sm px-2 py-1"
            >
                <ArrowLeft />
                Previous
            </button>

            {items.map((item, i) => 
                item == "ellipsis" ? (<Ellipsis key={`e-${i}`}/>) : (
                    <button
                    key={item}
                    onClick={() => onPageChange(item)}
                    aria-current={item === page ? "page" : undefined}
                    className={item === page ? "rounded-sm bg-primary px-2 text-white-text" : "px-2 hover:bg-surface-container rounded-sm enabled:cursor-pointer"}
                    >
                        {item}
                    </button>
                )
            )}

            <button
            type="button"
            onClick={() => onPageChange(page + 1)}
            disabled={page===totalPages}
            className="disabled:opacity-40 disabled:cursor-not-allowed flex flex-row gap-3 enabled:cursor-pointer enabled:hover:bg-surface-container-high rounded-sm px-2 py-1"
            >
                Next
                 <ArrowRight />
            </button>

        </nav>
    );
}