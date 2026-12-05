import { Plus } from "lucide-react";
import ProductTable from "./ProductTable";
import TableControl from "./TableControl";
import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import AddProductForm from "./forms/AddProductForm";
import type { Product } from "../types/types";
import { productsApi, toProduct } from "../products";

export default function ProductListingPage({ title }: { title: string }) {
  const [open, setOpen] = useState(false);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [, setSearchParams] = useSearchParams();

  async function reload() {
    try {
      const data = await productsApi.list();
      console.log(data);
      setProducts(data.map(toProduct));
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

  function openAddProductForm() {
      setOpen(!open);
  }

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
      <div className="px-4 py-4">
        {/* Header */}
        <div className="flex justify-between">
          <h1 className="text-3xl font-bold text-on-surface">{title}</h1>
          <button onClick={() => {openAddProductForm()}} className="bg-primary rounded-lg text-white p-2 flex items-center">
            <Plus className="p-1" /> Add product
          </button>
        </div>

        {/* Control */}
        <TableControl
          search={search}
          onSearchChange={(v) => { setSearch(v); resetPage(); }}
          category={category}
          onCategoryChange={(v) => { setCategory(v); resetPage(); }}
          status={status}
          onStatusChange={(v) => { setStatus(v); resetPage(); }}
          categoryOptions={categoryOptions}
        />

        {/* Table */}
        {error && <p className="text-red-600 my-2">{error}</p>}
        {loading ? (
          <p>Loading...</p>
        ) : (
          <ProductTable products={filtered} onChanged={reload} />
        )}

        <AddProductForm
          open={open}
          onClose={() => setOpen(false)}
          onSaved={() => {
            setOpen(false);
            reload();
          }}
        />
      </div>
    </>
  );
}