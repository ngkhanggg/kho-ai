import { useMemo, useState } from "react";
import { Plus } from "lucide-react";
import DataTableSection from "../components/ui/DataTableSection";
import DetailSideModal from "../components/modals/DetailSideModal";
import PageHeading from "../components/ui/PageHeading";
import Pagination from "../components/pagination/Pagination";
import { useFetch } from "../hooks/useFetch";
import { useFilters } from "../hooks/useFilters";
import { useModalTarget } from "../hooks/useModalTarget";
import { usePagination } from "../hooks/usePagination";
import { errorMessage } from "../lib/apiErrors";
import { productsApi } from "../api/productsApi";
import {
  categoryOptionsOf,
  emptyProductFilters,
  filterProducts,
} from "../services/productFilters";
import type { Product } from "../types/product";
import DeleteForm from "../components/product/forms/DeleteForm";
import ProductForm from "../components/product/forms/ProductForm";
import { productDetailFields, ProductDetailImage } from "../components/product/productDetail";
import { productColumns } from "../components/product/productColumns";
import TableControl from "../components/product/TableControl";

export default function ProductListingPage({ title }: { title: string }) {
  // Data
  const { data, loading, error, reload } = useFetch((signal) =>
    productsApi.list(signal, { includeInactive: true }),
  );
  const products = useMemo(() => data ?? [], [data]);

  // Filters + pagination (client-side: everything is already in memory)
  const { filters, update } = useFilters(emptyProductFilters);
  const filtered = useMemo(() => filterProducts(products, filters), [products, filters]);
  const categoryOptions = useMemo(() => categoryOptionsOf(products), [products]);
  const { items, page, totalPages, goTo } = usePagination(filtered);

  // Modals
  const [adding, setAdding] = useState(false);
  const view = useModalTarget<Product>();
  const edit = useModalTarget<Product>();
  const archive = useModalTarget<Product>();

  async function confirmArchive() {
    if (!archive.target) return;
    try {
      await productsApi.deactivate(archive.target.id);
      archive.close();
      reload();
    } catch (e) {
      alert(errorMessage(e));
    }
  }

  return (
    <main className="flex flex-col gap-10">
      <PageHeading title={title} />
      <button
          type="button"
          onClick={() => setAdding(true)}
          className="bg-primary rounded-lg w-fit text-white px-4 py-3 flex items-center"
        >
          <Plus className="p-1" /> Add product
        </button>

      <TableControl filters={filters} onChange={update} categoryOptions={categoryOptions} />

      <DataTableSection
        columns={productColumns({ onEdit: edit.show, onArchive: archive.show })}
        data={items}
        getRowKey={(p) => p.id}
        onRowClick={view.show}
        loading={loading}
        error={error}
        empty={{ title: "No products found.", description: "Try different filters, or add a product." }}
        footer={<Pagination page={page} totalPages={totalPages} onPageChange={goTo} />}
      />

      <DetailSideModal
        item={view.target}
        open={view.open}
        onClose={view.close}
        title={(p) => p.name}
        media={
          view.open && view.target ? (
            <ProductDetailImage key={view.target.id} product={view.target} />
          ) : null
        }
        fields={productDetailFields}
      />

      <ProductForm
        mode="add"
        open={adding}
        onClose={() => setAdding(false)}
        onSaved={() => {
          setAdding(false);
          reload();
        }}
      />
      <ProductForm
        key={edit.target?.id}
        mode="edit"
        product={edit.target}
        open={edit.open}
        onClose={edit.close}
        onSaved={() => {
          edit.close();
          reload();
        }}
      />
      <DeleteForm
        product={archive.target}
        open={archive.open}
        onClose={archive.close}
        onConfirm={confirmArchive}
      />
    </main>
  );
}
