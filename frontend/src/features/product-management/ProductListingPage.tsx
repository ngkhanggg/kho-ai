import { Plus } from "lucide-react";
import { fakeProducts } from "./fakeProducts";
import TablePagination, {
  usePagination,
} from "../../components/product-management/TablePagination";
import ProductTable from "../../components/product-management/ProductTable";
import TableControl from "../../components/product-management/TableControl";

export default function ProductListingPage({ title }: { title: string }) {
  const { items, start, page, totalPages, goTo } = usePagination(
    fakeProducts,
    10,
  );

  return (
    <>
      <div className="px-4 py-4">
        {/* Header */}
        <div className="flex justify-between">
          <h1 className="text-3xl font-bold text-on-surface">{title}</h1>
          <button className="bg-primary rounded-lg text-white p-2 flex items-center">
            <Plus className="p-1" /> Add product
          </button>
        </div>

        {/* Control */}
        <TableControl />

        {/* Table */}
        <ProductTable products={fakeProducts} />

        {/* Pagination */}
        <TablePagination page={page} totalPages={totalPages} onChange={goTo} />
      </div>
    </>
  );
}
