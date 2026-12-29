import { useEffect, useMemo, useState } from "react";
import { stockAlertsApi } from "@/api/stockAlertApi";
import { stockAlertColumns } from "@/components/stock/stockAlertColumns";
import ButtonWithoutIcon from "@/components/ui/ButtonWithoutIcon";
import DataTableSection from "@/components/ui/DataTableSection";
import { FilterToolbar, SelectFilter } from "@/components/ui/FilterBar";
import PageHeading from "@/components/ui/PageHeading";
import Pagination from "@/components/pagination/Pagination";
import { useFetch } from "@/hooks/useFetch";
import { useFilters } from "@/hooks/useFilters";
import { usePagination } from "@/hooks/usePagination";
import {
  ALERT_STATUS_OPTIONS,
  emptyStockAlertFilters,
  filterStockAlerts,
} from "@/services/stockAlertFilters";
import { StockAlert } from "@/types/stockalert";
import { useModalTarget } from "@/hooks/useModalTarget";
import StockDetailModal from "@/components/stock/StockDetailModal";

export default function StocksPage({ title }: { title: string }) {
  // Data
  const { data, loading, error } = useFetch(stockAlertsApi.list);
  let [allReadt, setAllReadt] = useState(false);

  // Read state changes on screen right away, then is sent to the API
  const [readIds, setReadIds] = useState<Set<string>>(new Set());
  const alerts = useMemo(
    () =>
      (data ?? []).map((a) => (readIds.has(a.id) ? { ...a, read: true } : a)),
    [data, readIds],
  );
  const unreadIds = alerts.filter((a) => !a.read).map((a) => a.id);

  const markRead = (ids: string[]) => {
    if (ids.length === 0) return;
    setReadIds((prev) => new Set([...prev, ...ids]));
    void stockAlertsApi.markRead(ids);
  };

  // Filters + pagination (client-side)
  const { filters, update, reset, isDirty } = useFilters(
    emptyStockAlertFilters,
  );
  const filtered = useMemo(
    () => filterStockAlerts(alerts, filters),
    [alerts, filters],
  );
  const { items, page, totalPages, goTo } = usePagination(filtered);

  const detail = useModalTarget<StockAlert>();
  const openDetail = (a: StockAlert) => {
    markRead([a.id]);
    detail.show(a);
  };

  return (
    <div className="flex flex-col gap-10">
      <PageHeading title={title} />
      <main className="flex flex-col gap-6">
        <FilterToolbar
          search={filters.search}
          onSearchChange={(search) => update({ search })}
        >
          <ButtonWithoutIcon
            text="Mark all as read"
            buttonStyle={
              unreadIds.length > 0 ? "button-small" : " button-small-disabled"
            }
            disabled={unreadIds.length === 0}
            onClick={() =>
              markRead(alerts.filter((a) => !a.read).map((a) => a.id))
            }
          />
          <SelectFilter
            label="Stock Status:"
            options={ALERT_STATUS_OPTIONS}
            value={filters.status}
            onChange={(status) => update({ status })}
          />
        </FilterToolbar>

        <DataTableSection
          columns={stockAlertColumns}
          data={items}
          getRowKey={(a) => a.id}
          onRowClick={openDetail}
          loading={loading}
          error={error}
          empty={
            isDirty
              ? {
                  title: "No alerts match your filters",
                  description: "Try a different search or stock status.",
                  action: (
                    <ButtonWithoutIcon
                      text="Clear Filters"
                      buttonStyle="button-primary"
                      onClick={reset}
                    />
                  ),
                }
              : {
                  title: "No stock alerts",
                  description:
                    "Products show up here when they run low, run out or pile up.",
                }
          }
          footer={
            <Pagination
              page={page}
              totalPages={totalPages}
              onPageChange={goTo}
            />
          }
        />
      </main>
      <StockDetailModal
        alert={detail.target}
        open={detail.open}
        onClose={detail.close}
      />
    </div>
  );
}
