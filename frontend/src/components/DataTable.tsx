import { ReactNode } from "react";

export type Column<T> = {
  header: string;
  render: (row: T) => ReactNode;
  className?: string
};

// Function getRowKey helps in inventory history table when both sku and productId are duplicates acorss transactions
type DataTableProps<T> = {
  columns: Column<T>[];
  data: T[];
  getRowKey: (row: T) => string | number;
  loading?: boolean;
  skeletonRows?: number;
};

export default function DataTable<T>({
  columns,
  data,
  getRowKey,
  loading,
  skeletonRows
}: DataTableProps<T>) {
  const showSkeleton = loading && data.length === 0;
  return (
    <table className="w-full table-fixed border border-separate border-spacing-0 rounded-xl overflow-hidden border-outline">
      <thead>
        <tr className="bg-surface-container-highest text-left">
          {columns.map((col, i) => (
            <th
              key={i}
              className={`text-on-surface-variant font-medium px-4 py-3 ${col.className ?? ""}`}
            >
              {col.header}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        { showSkeleton ? Array.from({ length: skeletonRows ?? 10 }, (_, i) => (
          <tr key={i}>
            {columns.map((_, j) => (
              <td key={j} className="px-3 py-2"></td>
            ))}
          </tr>
        ))
        : data.map((row, i) => (
          <tr
            key={getRowKey(row)}
            className={`cursor-pointer motion-safe:hover:-translate-y-0.5 hover:z-10 hover:shadow-md ${i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"}`}
          >
            {columns.map((col, j) => (
              <td key={j} className="truncate px-3 py-2">
                {col.render(row)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
