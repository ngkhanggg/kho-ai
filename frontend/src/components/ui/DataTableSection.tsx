import { PackageOpen, TriangleAlert } from "lucide-react";
import type { ReactNode } from "react";
import DataTable, { type DataTableProps } from "@/components/ui/DataTable";
import EmptyPage from "@/components/ui/EmptyPage";

type DataTableSectionProps<T> = DataTableProps<T> & {
  error: string | null;
  empty: { title: string; description: string, action?: ReactNode };
  footer?: ReactNode; // pagination
};

// Every list page renders its table the same way:
// error -> empty state -> table (dimmed while refetching) + footer.
export default function DataTableSection<T>({
  error,
  empty,
  footer,
  ...table
}: DataTableSectionProps<T>) {
  if (error) {
    return (
      <EmptyPage
        icon={<TriangleAlert size={40} />}
        title="Couldn't load the data"
        description={error}
      />
    );
  }

  if (!table.loading && table.data?.length === 0) {
    return (
      <EmptyPage
        icon={<PackageOpen size={40} />}
        title={empty.title}
        description={empty.description}
        action={empty.action}
      />
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div className={table.loading && (table.data?.length ?? 0) > 0 ? "opacity-60" : ""}>
        <DataTable {...table} />
      </div>
      {footer}
    </div>
  );
}
