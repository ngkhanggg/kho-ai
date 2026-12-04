import { Plus } from "lucide-react";
import { fakeProducts } from "./fakeProducts";
import ProductTable from "../../components/product-management/ProductTable";
import TableControl from "../../components/product-management/TableControl";
import TablePagination from "../../components/product-management/TablePagination";
import { useState } from "react";
import AddProductForm from "../../components/product-management/forms/AddProductForm";

export default function ProductListingPage({ title }: { title: string }) {
  const [open, setOpen] = useState(false);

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
        <ProductTable products={fakeProducts} />

        <AddProductForm
            open={open}
            onClose={() => setOpen(false)}
        />
      </div>
    </>
  );
}
