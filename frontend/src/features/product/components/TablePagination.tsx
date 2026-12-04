import { ArrowLeft, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

type PaginationProps = {
  page: number;
  totalPages: number;
};

export default function TablePagination({ page, totalPages }: PaginationProps) {
  const pages = Array.from({ length: totalPages }, (_, i) => i + 1);

  return (
    <nav className="flex justify-center items-center gap-2 mt-4">
      {page > 1 && (
        <Link className="flex" to={`?page=${page - 1}`}>
          <ArrowLeft /> Prev
        </Link>
      )}

      {pages.map((p) => (
        <Link
          key={p}
          to={`?page=${p}`}
          className={p === page ? "font-bold underline" : ""}
        >
          {p}
        </Link>
      ))}

      {page < totalPages && (
        <Link className="flex" to={`?page=${page + 1}`}>
          Next <ArrowRight />
        </Link>
      )}
    </nav>
  );
}
