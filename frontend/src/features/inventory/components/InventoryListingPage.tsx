import { useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import ProductTable from "../../product/components/ProductTable";
import { fakeProducts } from "../../product/services/fakeProducts";
import type { Product } from "../../product/types/types";
import AdjustStockForm from "./AdjustStockForm";
import TableControl from "../../product/components/TableControl";

export default function InventoryListingPage() {
    const [adjusting, setAdjusting] = useState<Product | null>(null);
    const [adjustOpen, setAdjustOpen] = useState(false);
    const [search, setSearch] = useState("");
    const [category, setCategory] = useState("");
    const [status, setStatus] = useState("");
    const [, setSearchParams] = useSearchParams();

    function resetPage() {
        setSearchParams((prev) => {
            prev.delete("page");
            return prev;
        });
    }

    const categoryOptions = useMemo(
        () =>
            [...new Set(fakeProducts.map((p) => p.cat))]
                .filter(Boolean)
                .sort()
                .map((c) => ({ value: c, label: c })),
        []
    );

    const filtered = useMemo(() => {
        const q = search.trim().toLowerCase();
        return fakeProducts.filter((p) => {
            const matchSearch =
                !q ||
                p.name.toLowerCase().includes(q) ||
                p.sku.toLowerCase().includes(q);
            const matchCategory = !category || p.cat === category;
            const matchStatus = !status || p.status.trim().toLowerCase() === status;
            return matchSearch && matchCategory && matchStatus;
        });
    }, [search, category, status]);

    return (
        <>
            <div>
                <TableControl
                    search={search}
                    onSearchChange={(v) => { setSearch(v); resetPage(); }}
                    category={category}
                    onCategoryChange={(v) => { setCategory(v); resetPage(); }}
                    status={status}
                    onStatusChange={(v) => { setStatus(v); resetPage(); }}
                    categoryOptions={categoryOptions}
                />

                <ProductTable
                    products={filtered}
                    onAdjust={(product) => {
                        setAdjusting(product);
                        setAdjustOpen(true);
                    }}
                />

                <AdjustStockForm
                    key={adjusting?.sku}
                    product={adjusting}
                    open={adjustOpen}
                    onClose={() => setAdjustOpen(false)}
                />
            </div>
        </>
    );
}