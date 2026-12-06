import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import ProductTable from "../../product/components/ProductTable";
import { productsApi, toProduct } from "../../product/products";
import { inventoryApi } from "../inventory";
import type { Product } from "../../product/types/types";
import AdjustStockForm from "./AdjustStockForm";
import TableControl from "../../product/components/TableControl";

export default function InventoryListingPage() {
    const [products, setProducts] = useState<Product[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [adjusting, setAdjusting] = useState<Product | null>(null);
    const [adjustOpen, setAdjustOpen] = useState(false);
    const [search, setSearch] = useState("");
    const [category, setCategory] = useState("");
    const [status, setStatus] = useState("");
    const [, setSearchParams] = useSearchParams();

    async function reload() {
        try {
            const [prods, inv] = await Promise.all([
                productsApi.list(),
                inventoryApi.list(),
            ]);
            const stockById = new Map(inv.map((i) => [i.product_id, i.stock_quantity]));
            setProducts(
                prods.map((p) => ({
                    ...toProduct(p),
                    stock: stockById.get(p.product_id) ?? 0,
                }))
            );
            setError("");
        } catch (e) {
            setError((e as Error).message);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        reload();
    }, []);

    function resetPage() {
        setSearchParams((prev) => {
            prev.delete("page");
            return prev;
        });
    }

    const categoryOptions = useMemo(
        () =>
            [...new Set(products.map((p) => p.cat))]
                .filter(Boolean)
                .sort()
                .map((c) => ({ value: c, label: c })),
        [products]
    );

    const filtered = useMemo(() => {
        const q = search.trim().toLowerCase();
        return products.filter((p) => {
            const matchSearch =
                !q ||
                p.name.toLowerCase().includes(q) ||
                p.sku.toLowerCase().includes(q);
            const matchCategory = !category || p.cat === category;
            const matchStatus = !status || p.status.trim().toLowerCase() === status;
            return matchSearch && matchCategory && matchStatus;
        });
    }, [products, search, category, status]);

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

                {error && <p className="text-red-600 my-2">{error}</p>}
                {loading ? (
                    <p>Loading...</p>
                ) : (
                    <ProductTable
                        products={filtered}
                        onAdjust={(product) => {
                            setAdjusting(product);
                            setAdjustOpen(true);
                        }}
                    />
                )}

                <AdjustStockForm
                    key={adjusting?.id}
                    product={adjusting}
                    open={adjustOpen}
                    onClose={() => setAdjustOpen(false)}
                    onSaved={reload}
                />
            </div>
        </>
    );
}