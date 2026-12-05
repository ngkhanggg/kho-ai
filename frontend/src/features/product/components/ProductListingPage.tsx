import { Plus } from "lucide-react";
import ProductTable from "./ProductTable";
import TableControl from "./TableControl";
import { useEffect, useState } from "react";
import AddProductForm from "./forms/AddProductForm";
import type { Product } from "../types/types";
import { productsApi, toProduct } from "../products";
import { fakeProducts } from "../services/fakeProducts";


export default function ProductListingPage({ title }: { title: string }) {
  const [open, setOpen] = useState(false);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function reload() {
    try {
      const data = await productsApi.list();
      // console.log(data);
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
        <TableControl />

        {/* Table */}
        {error && <p className="text-red-600 my-2">{error}</p>}
        {loading ? (
          <p>Loading...</p>
        ) : (
          <ProductTable products={fakeProducts} onChanged={reload} />
        )}

        <AddProductForm
            open={open}
            onClose={() => setOpen(false)}
            // onSaved={() => {
            //   setOpen(false);
            //   reload();
            // }}
        />
      </div>
    </>
  );
}
