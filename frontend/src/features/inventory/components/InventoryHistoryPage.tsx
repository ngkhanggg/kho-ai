import DataTable from "../../../components/DataTable";
import { SelectFilter, DateFilter, SearchBar } from "../../../components/FilterBar";
import { historyColumns } from "./tableColumns";
import { useInventoryHistory } from "../hooks/useInventoryHistory";
import { emptyHistoryFilters } from "./historyFilters";
import { HistoryFilters } from "../types/historyTypes";
import { useState } from "react";
import usePageParam from "../hooks/usePageParams";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { typeOptions } from "../api/inventoryHistoryApi";
import { AdjustmentType } from "../types/historyTypes";
import EmptyPage from "../../../components/EmptyPage";
import { PackageOpen } from "lucide-react";


export default function InventoryHistoryPage() {
    // State
    const [filters, setFilters] = useState<HistoryFilters>(emptyHistoryFilters);
    const { page, goTo } = usePageParam();
    // Getting data
    const { rows, hasNext, loading, error } = useInventoryHistory(filters, page, 10);

    const update = (patch: Partial<HistoryFilters>) => {
        setFilters((f) => ({ ...f, ...patch }));
        goTo(1);
    }

    return (
        <main className="flex gap-6 flex-col">
            {/* Filter Controls */}
            <section className="flex flex-row items-center justify-between">
                <SearchBar value={filters.search} onChange={(v) => update({ search: v })} /> 
                
                <div className="flex flex-row gap-6">
                    <SelectFilter 
                     label="Transaction Type" 
                     options={typeOptions} 
                     value={filters.type}
                     onChange={(v) => update({ type: v as AdjustmentType | "" })}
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
            <section className="flex flex-col gap-6">
                {error ? (
                    <p role="alert">{error}</p>
                ) : rows.length === 0 && !loading ? (
                     <EmptyPage icon={<PackageOpen size={40} />} title={"No inventory records found."} description="Have a change in stock? Update here."/>
                ) : (
                    <div>
                        <DataTable columns={historyColumns} data={rows} getRowKey={(r) => r.id} loading={loading} skeletonRows={10} />

                    <nav aria-label="Pagination" className="flex items-center justify-center gap-6">
                        <button
                        type="button"
                        onClick={() => goTo(page - 1)}
                        disabled={page===1}
                        className="disabled:opacity-40 disabled:cursor-not-allowed flex flex-row  gap-3 enabled:cursor-pointer enabled:hover:bg-surface-container-high rounded-sm px-2 py-1"
                        >
                            <ArrowLeft />
                            Previous
                        </button>

                        <button
                        onClick={() => goTo(page)}
                        className={"rounded-sm bg-primary px-2 text-white-text"}
                        >
                            {page}
                        </button>

                        <button
                        type="button"
                        onClick={() => goTo(page + 1)}
                        disabled={!hasNext}
                        className="disabled:opacity-40 disabled:cursor-not-allowed flex flex-row gap-3 enabled:cursor-pointer enabled:hover:bg-surface-container-high rounded-sm px-2 py-1"
                        >
                            Next
                            <ArrowRight />
                        </button>

                    </nav>
                    </div>
                    
                )}
            </section>

            
        </main>
    )
}