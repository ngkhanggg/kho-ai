import DataTable from "../../components/DataTable";
import { SelectFilter, DateFilter, SearchBar } from "../../components/FilterBar";
import Pagination from "../../components/pagination/Pagination";
import usePagination from "../../hooks/usePagination";
import { historyColumns } from "./tableColumns";
import { inventoryHistoryData } from "./mockData";
import { useInventoryHistory } from "../../hooks/useInventoryHistory";
import { emptyHistoryFilters, HistoryFilters, historyFilters } from "./historyFilters";
import { useMemo, useState } from "react";

export default function InventoryHistoryPage() {
    // Getting data
    const { rows, loading, error } = useInventoryHistory();

    // State
    const [filters, setFilters] = useState<HistoryFilters>(emptyHistoryFilters);
    const filtered = useMemo(() => historyFilters(rows, filters), [rows, filters]);

    // Pagination
    const { items, page, totalPages, goTo } = usePagination(filtered);

    const update = (patch: Partial<HistoryFilters>) => {
        setFilters((f) => ({ ...f, ...patch }));
        goTo(1);
    }

    // TODO: implement UI for loading and error state
    if (loading) return <p>Loading...</p>
    if (error) return <p>{error}</p>

    return (
        <main className="flex gap-6 flex-col">
            {/* Filter Controls */}
            <section className="flex flex-row items-center justify-between">
                {/* TODO: implement onChange value */}
                <SearchBar value={filters.search} onChange={(v) => update({ search: v })} /> 
                
                {/* TODO: implement value and onChange */}
                <div className="flex flex-row gap-6">
                    <SelectFilter 
                     label="Transaction Type" 
                     options={["Stock In", "Stock Out", "Stock Correction"]} 
                     value={filters.type}
                     onChange={(v) => update({ type: v })}
                    />
                    <DateFilter 
                     label="From: " 
                     value={filters.from}
                     onChange={(v) => update({ from: v })}
                    />
                    <DateFilter 
                     label="To: " 
                     value={filters.to}
                     onChange={(v) => update({ to: v })}
                    />
                </div>
            </section>

            {/* Main Table */}
            {/* TODO: add Empty Page */}
            {items.length === 0 ? (
                <p>No transactions found.</p>
                ) : (
                    <DataTable columns={historyColumns} data={items} getRowKey={(r) => r.productId} />
                )
            }

            {/* Pagination */}
            <Pagination page={page} totalPages={totalPages} onPageChange={goTo} />
        </main>
    )
}