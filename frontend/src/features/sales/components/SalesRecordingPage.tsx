import { useMemo, useState } from "react";
import { SearchBar } from "../../../components/FilterBar";
import DataTableSection from "../../../components/DataTableSection";
import Pagination from "../../../components/pagination/Pagination";
import { usePageParam } from "../../../hooks/usePageParam";
import { useSelection } from "../hooks/useSelection";
import { recordingColumns } from "./recordingColumns";
import { useProductListing } from "../hooks/useSaleListing";
import ButtonWithIcon from "../../../components/ButtonWithIcon";
import { Plus } from "lucide-react";
import { useLocation, useNavigate } from "react-router-dom";


const PAGE_SIZE = 10;

export default function SalesRecordingPage() {
  const [search, setSearch] = useState("");
  const { page, goTo } = usePageParam();
  const navigate = useNavigate();
  const location = useLocation();
  const initialIds = (location.state?.selectedIds ?? []) as string[];

  const filters = useMemo(() => ({ search }), [search]);

  const { rows, hasNext,allRows, loading, error } = useProductListing(filters, page, PAGE_SIZE);

  const sel = useSelection(rows.map((r) => r.id), initialIds);

    const hasSelection = sel.count > 0;

    const handleAddTransaction = () => {
        const chosen = allRows.filter((r) => sel.isSelected(r.id));
        navigate("/sales/recording/new", { state: { items: chosen } });
    };

  // Rebuilt only when the selection changes
  const columns = useMemo(() => recordingColumns(sel), [sel]);

  return (
    <main className="flex flex-col gap-6">
        <div className="flex justify-between">
            <SearchBar value={search} onChange={(v) => { setSearch(v); goTo(1, { replace: true }); }} />

            <div className="flex items-center gap-4">
                <label className="flex items-center gap-2">
                <input
                    type="checkbox"
                    aria-label="Select all products"
                    checked={sel.allSelected}
                    ref={(el) => {
                    if (el) el.indeterminate = sel.someSelected && !sel.allSelected;
                    }}
                    onChange={sel.toggleAll}
                />
                <span>{sel.count} {sel.count === 1 ? "item" : "items"} selected</span>
                </label>

                <ButtonWithIcon
                icon={<Plus />}
                text="Add a transaction"
                buttonStyle={hasSelection ? "button-primary" : "button-disabled"}
                disabled={!hasSelection}
                onClick={handleAddTransaction}
                />
            </div>
        </div>
      

      <DataTableSection
        columns={columns}
        data={rows}
        getRowKey={(r) => r.id}
        loading={loading}
        error={error}
        skeletonRows={PAGE_SIZE}
        empty={{
          title: "No products found",
          description: "Try a different search.",
        }}
        footer={<Pagination page={page} hasNext={hasNext} onPageChange={goTo} />}
      />
    </main>
  );
}