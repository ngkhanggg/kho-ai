import DataTableSection from "../../../components/DataTableSection";
import { DateFilter } from "../../../components/FilterBar";
import ClearFilter from "../../../components/ClearFilter";
import Pagination from "../../../components/pagination/Pagination";
import { useFilters } from "../../../hooks/useFilters";
import { usePageParam } from "../../../hooks/usePageParam";
import { useSalesHistory } from "../hooks/useSalesHistory";
import { emptySalesHistoryQuery } from "../services/historyFilters";
import { historyColumns } from "./salesHistoryColumns";
import { Link, useNavigate } from "react-router-dom";
import ButtonWithoutIcon from "../../../components/ButtonWithoutIcon";
import { isReversedRange } from "../../../lib/dateRange";
import { useToast } from "../../../components/toast/useToast";
import { useEffect } from "react";

const PAGE_SIZE = 10;

export default function SalesHistoryPage() {
  const { filters, update, reset, isDirty } = useFilters(
    emptySalesHistoryQuery,
  );
  const { page, goTo } = usePageParam();

  // Server-side filtering + pagination: the backend returns one page at a time
  const { rows, hasNext, loading, error } = useSalesHistory(
    filters,
    page,
    PAGE_SIZE,
  );

  //   Guard Date filters: FROM date can't be after TO date
  const toast = useToast();
  const changeFrom = (from: string) => {
    if (isReversedRange(from, filters.to)) {
      toast.warning("Invalid date range", "Start date can't be after end date.");
      return;
    };
    update({ from });
  };

  const changeTo = (to: string) => {
    if (isReversedRange(filters.from, to)) {
      toast.warning("Invalid date range", "End date can't be before start date.");
      return;
    };
    update({ to });
  };

  const pastEnd = !loading && !error && rows.length === 0 && page > 1;
  useEffect(() => {
    if (pastEnd) goTo(1, { replace: true });
  }, [pastEnd, goTo]);

  const navigate = useNavigate();

  return (
    <main className="flex flex-col gap-6">
      <div className="flex justify-end gap-4">
        {isDirty && <ClearFilter onClick={reset} />}
        <DateFilter
          label="From: "
          value={filters.from}
          onChange={changeFrom}
        />
        <DateFilter
          label="To: "
          value={filters.to}
          onChange={changeTo}
        />
      </div>

      <DataTableSection
        columns={historyColumns}
        data={rows}
        getRowKey={(r) => r.id}
        onRowClick={(r) => navigate(`/sales/history/${r.id}`)}
        loading={loading || pastEnd}
        error={error}
        skeletonRows={PAGE_SIZE}
        empty={
          isDirty
            ? {
                title: "No transactions match your filters",
                description: "Try a different date range.",
                action: (
                    <ButtonWithoutIcon text="Clear Filters" buttonStyle="button-primary" onClick={reset} />
                ),
              }
            : {
                title: "No sales recorded yet",
                description: "Record your first sale to see it here.",
                action: <Link to="/sales/recording" className="button-primary">Record a sale</Link>,
              }
        }
        footer={
          <Pagination page={page} hasNext={hasNext} onPageChange={goTo} />
        }
      />
    </main>
  );
}
