import { ReactNode } from "react";
import Skeleton from "@/components/ui/Skeleton";

export type Column<T> = {
  header: string | ReactNode;
  render: (row: T) => ReactNode;
  className?: string;
  skeleton?: ReactNode; // loading placeholder, when the default bar does not fit
};

// Different widths per column so the placeholder rows look like text, not a grid of boxes
const SKELETON_WIDTHS = ["w-1/2", "w-3/4", "w-2/3", "w-3/5"];

// getRowKey: history rows share sku/productId across transactions, so each table says what is unique
export type DataTableProps<T> = {
  columns: Column<T>[];
  data?: T[];
  getRowKey: (row: T) => string | number;
  onRowClick?: (row: T) => void;
  summary?: ReactNode[];
  loading?: boolean;
  skeletonRows?: number;
  className?: string; // to enable scroll
  rowClassName?: string; // e.g. a row height; also applied to the loading rows
};

export default function DataTable<T>({
  columns,
  data,
  getRowKey,
  onRowClick,
  summary,
  loading,
  skeletonRows = 10,
  className = "",
  rowClassName = "",
}: DataTableProps<T>) {
  const rows = data ?? [];
  const showSkeleton = loading && rows.length === 0;
  return (
    <div
      className={`overflow-auto rounded-xl border border-outline ${className}`}
    >
      <table
        aria-busy={loading}
        className="w-full table-fixed border-separate border-spacing-0"
      >
        <thead>
          <tr className="text-left">
            {columns.map((col, i) => (
              <th
                key={i}
                // sticky: the header stays visible while the rows scroll (z-20 so hovered rows pass under it)
                className={`sticky top-0 z-20 bg-surface-container-highest text-on-surface-variant font-medium px-4 py-3 ${col.className ?? ""}`}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {showSkeleton
            ? Array.from({ length: skeletonRows }, (_, i) => (
                // Same zebra stripes and padding as real rows, so nothing jumps when data arrives
                <tr
                  key={i}
                  className={`${rowClassName} ${
                    i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"
                  }`}
                >
                  {columns.map((col, j) => (
                    <td key={j} className="px-3 py-2">
                      {col.skeleton ?? (
                        <Skeleton
                          className={`h-6 ${SKELETON_WIDTHS[j % SKELETON_WIDTHS.length]}`}
                        />
                      )}
                    </td>
                  ))}
                </tr>
              ))
            : rows.map((row, i) => (
                <tr
                  key={getRowKey(row)}
                  onClick={onRowClick && (() => onRowClick(row))}
                  tabIndex={onRowClick ? 0 : undefined}
                  onKeyDown={
                    onRowClick &&
                    ((e) => {
                      // Only the row itself: Enter on a button inside it is that button's
                      if (e.key === "Enter" && e.target === e.currentTarget) onRowClick(row);
                    })
                  }
                  className={`${rowClassName} motion-safe:hover:-translate-y-0.5 hover:z-10 hover:shadow-md ${
                    onRowClick
                      ? "cursor-pointer focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-primary"
                      : ""
                  } ${i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"}`}
                >
                  {columns.map((col, j) => (
                    <td key={j} className="truncate px-3 py-2">
                      {col.render(row)}
                    </td>
                  ))}
                </tr>
              ))}
        </tbody>
        {summary && (
          <tfoot>
            <tr className="font-medium">
              {summary.map((cell, i) => (
                // sticky bottom: the total stays visible while the rows scroll
                <td
                  key={i}
                  className="sticky bottom-0 z-20 bg-surface-container-high px-3 py-3"
                >
                  {cell}
                </td>
              ))}
            </tr>
          </tfoot>
        )}
      </table>
    </div>
  );
}
