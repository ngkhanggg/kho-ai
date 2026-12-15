import DataTableSection from "../components/ui/DataTableSection";
import DetailSideModal from "../components/modals/DetailSideModal";
import { DateFilter, FilterToolbar, SelectFilter } from "../components/ui/FilterBar";
import Pagination from "../components/pagination/Pagination";
import { useFilters } from "../hooks/useFilters";
import { useModalTarget } from "../hooks/useModalTarget";
import { usePageParam } from "../hooks/usePageParam";
import { useInventoryHistory } from "../hooks/useInventoryHistory";
import { adjustmentOptions } from "../services/adjustment";
import { emptyHistoryQuery } from "../services/inventoryHistoryFilters";
import type { InventoryHistoryRow } from "../types/inventory";
import { historyColumns } from "../components/inventory/historyColumns";
import { historyDetailFields } from "../components/inventory/historyDetail";
import { useProductScope } from "../hooks/useProductScope";
import { useMemo } from "react";
import { X } from "lucide-react";

const PAGE_SIZE = 10;

export default function InventoryHistoryPage() {
  const { filters, update } = useFilters(emptyHistoryQuery);
  const { page, goTo } = usePageParam();

  // For See History
  const scope = useProductScope();
  const query = useMemo(
    () => ({ ...filters, productId: scope.productId }),
    [filters, scope.productId],
  );

  // Server-side filtering + pagination: the backend returns one page at a time
  const { rows, hasNext, loading, error } = useInventoryHistory(query, page, PAGE_SIZE);
  const view = useModalTarget<InventoryHistoryRow>();

  return (
    <main className="flex flex-col gap-6">

      <FilterToolbar search={filters.search} onSearchChange={(search) => update({ search })}>
        <SelectFilter
          label="Transaction Type"
          options={adjustmentOptions}
          value={filters.type}
          onChange={(type) => update({ type })}
        />
        <DateFilter label="From: " value={filters.from} onChange={(from) => update({ from })} />
        <DateFilter label="To: " value={filters.to} onChange={(to) => update({ to })} />
      </FilterToolbar>

      <DataTableSection
        columns={historyColumns}
        data={rows}
        getRowKey={(r) => r.id}
        onRowClick={view.show}
        loading={loading}
        error={error}
        skeletonRows={PAGE_SIZE}
        empty={{
          title: "No inventory records found.",
          description: scope.productId
            ? "This product has no matching transactions."
            : "Have a change in stock? Update here.",
        }}
        footer={<Pagination page={page} hasNext={hasNext} onPageChange={goTo} />}
      />

      <DetailSideModal
        item={view.target}
        open={view.open}
        onClose={view.close}
        title="Transaction Detail"
        image={(r) => ({ src: r.imageUrl, alt: r.productName })}
        fields={historyDetailFields}
      />
    </main>
  );
}
