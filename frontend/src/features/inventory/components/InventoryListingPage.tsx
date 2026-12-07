import { useMemo } from "react";
import DataTableSection from "../../../components/DataTableSection";
import DetailSideModal from "../../../components/DetailSideModal";
import Pagination from "../../../components/pagination/Pagination";
import { useFetch } from "../../../hooks/useFetch";
import { useFilters } from "../../../hooks/useFilters";
import { useModalTarget } from "../../../hooks/useModalTarget";
import { usePagination } from "../../../hooks/usePagination";
import { FilterToolbar, SelectFilter, toOptions } from "../../../components/FilterBar";
import { inventoryApi } from "../api/inventoryApi";
import {
  emptyListingFilters,
  filterListing,
  STOCK_STATUS_OPTIONS,
} from "../services/listingFilters";
import type { StockedProduct } from "../types/listingTypes";
import AdjustStockForm from "./AdjustStockForm";
import { listingDetailFields } from "./listingDetail";
import { listingColumns } from "./listingColumns";

export default function InventoryListingPage() {
  // Data
  const { data, loading, error, reload } = useFetch(inventoryApi.listStocked);
  const products = useMemo(() => data ?? [], [data]);

  // Filters + pagination (client-side: the API returns everything)
  const { filters, update } = useFilters(emptyListingFilters);
  const filtered = useMemo(() => filterListing(products, filters), [products, filters]);
  const categoryOptions = useMemo(() => toOptions(products.map((p) => p.cat)), [products]);
  const { items, page, totalPages, goTo } = usePagination(filtered);

  // Modals
  const view = useModalTarget<StockedProduct>();
  const adjust = useModalTarget<StockedProduct>();

  return (
    <main className="flex flex-col gap-6">
      <FilterToolbar search={filters.search} onSearchChange={(search) => update({ search })}>
        <SelectFilter
          label="Category:"
          options={categoryOptions}
          value={filters.category}
          onChange={(category) => update({ category })}
        />
        <SelectFilter
          label="Stock Status:"
          options={STOCK_STATUS_OPTIONS}
          value={filters.stockStatus}
          onChange={(stockStatus) => update({ stockStatus })}
        />
      </FilterToolbar>

      <DataTableSection
        columns={listingColumns(adjust.show)}
        data={items}
        getRowKey={(p) => p.id}
        onRowClick={view.show}
        loading={loading}
        error={error}
        empty={{ title: "No products found.", description: "Add a product to start tracking stock." }}
        footer={<Pagination page={page} totalPages={totalPages} onPageChange={goTo} />}
      />

      <DetailSideModal
        item={view.target}
        open={view.open}
        onClose={view.close}
        title="Inventory Detail"
        image={(p) => ({ src: p.img, alt: p.name })}
        fields={listingDetailFields}
      />

      <AdjustStockForm
        key={adjust.target?.id}
        product={adjust.target}
        open={adjust.open}
        onClose={adjust.close}
        onSaved={reload}
      />
    </main>
  );
}
