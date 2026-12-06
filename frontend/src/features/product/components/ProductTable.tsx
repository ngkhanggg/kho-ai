import { Diff, Ellipsis } from "lucide-react";
import type { Product } from "../types/types";
import ActiveChip from "./chips/ActiveChip";
import InActiveChip from "./chips/InActiveChip";
import { useLocation, useSearchParams } from "react-router-dom";
import ProductSideModal from "./ProductSideModal";
import { useState } from "react";
import InventorySideModal from "../../inventory/components/InvetorySideModal";
import EditProductForm from "./forms/EditProductForm";
import DeleteForm from "./forms/DeleteForm";
import { productsApi } from "../products";
import Pagination from "../../../components/pagination/Pagination";

const ITEM_PER_PAGE = 10;

export default function ProductTable({ products, onChanged, onAdjust }: { products: Product[]; onChanged?: () => void; onAdjust?: (product:Product) => void;}) {
  // View Modal
  const [selected, setSelected] = useState<Product | null>(null);
  const [open, setOpen] = useState(false);

  // Edit Modal
  const [editing, setEditing] = useState<Product | null>(null);
  const [editOpen, setEditOpen] = useState(false);

  // Delete Modal
  const [deleting, setDeleting] = useState<Product | null>(null);
  const [deleteOpen, setDeleteOpen] = useState(false);

  // Location
  const [searchParams, setSearchParams] = useSearchParams();
  const location = useLocation();
  const currentPath = location.pathname;
  const isProduct = currentPath === "/products";

  // Pagination
  const totalPages = Math.max(1, Math.ceil(products.length / ITEM_PER_PAGE));
  const page = Math.min(
    Math.max(1, Number(searchParams.get("page")) || 1),
    totalPages
  );
  const start = (page - 1) * ITEM_PER_PAGE;
  const pageItems = products.slice(start, start + ITEM_PER_PAGE);

  function changePage(p: number) {
  setSearchParams((prev) => {
    prev.set("page", String(p));
    return prev;
  });
}

  function openProduct(product: Product) {
    setSelected(product);
    setOpen(true);
  }

  return (
    <>
      <table className="w-full table-fixed border border-separate border-spacing-0 rounded-xl overflow-hidden border-outline">
        <thead>
          <tr className="bg-surface-container-highest text-left">
            <th className="p-4 w-[39%] text-on-surface-variant font-normal">
              Product
            </th>
            <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              SKU
            </th>
            <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              Category
            </th>
            {!isProduct && <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              Stock Quantity
            </th>}
          {isProduct && <th className="p-4 w-[14%] text-on-surface-variant font-normal">
            Unit Price
          </th>}
            <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              Product Status
            </th>
            <th className="p-4 w-[5%]"></th>
          </tr>
        </thead>

        <tbody>
          {pageItems.map((product, i) => (
            <tr
              key={product.id}
              className={
                i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"
              }
            >
              <td className="p-2">
                <div className="flex items-center gap-2">
                  <img
                    src={product.img ? product.img : ""}
                    alt=""
                    className="w-8 h-8 rounded-lg"
                  />
                  <span
                    className="cursor-pointer"
                    onClick={() => openProduct(product)}
                  >
                    {product.name}
                  </span>
                </div>
              </td>
              <td className="p-2">{product.sku}</td>
              <td className="p-2">{product.cat}</td>
              <td className="p-2">{isProduct ? product.price : product.stock}</td>
              <td className="p-2">
                {product.status.trim().toLowerCase() === "active" ? (
                  <ActiveChip />
                ) : (
                  <InActiveChip />
                )}
              </td>
              {!isProduct && (
                <td className="p-2">
                  <button
                    onClick={() => onAdjust?.(product)}
                    className="flex cursor-pointer p-1 items-center gap-1 border-1 text-on-secondary-container bg-secondary-container rounded-xl"
                  >
                    <Diff /> Adjust
                  </button>
                </td>
              )}
              {isProduct && <td className="p-2" onClick={(e) => e.stopPropagation()}>
                <div className="relative w-8 h-8">
                  <select
                    className="absolute inset-0 w-full h-full appearance-none opacity-0 cursor-pointer"
                    value=""
                    onChange={(e) => {
                      if (e.target.value === "edit") {
                        setEditing(product);
                        setEditOpen(true);
                      }
                      // To do
                      if (e.target.value === "archive") {
                        setDeleting(product);
                        setDeleteOpen(true);
                      }
                    }}
                  >
                    <option value="" disabled hidden></option>
                    <option value="edit" >Edit</option>
                    <option value="archive">Archive</option>
                  </select>

                  <Ellipsis className="pointer-events-none" />
                </div>
              </td>}
            </tr>
          ))}
        </tbody>
      </table>

      <Pagination page={page} totalPages={totalPages} onPageChange={changePage} />
      
      {isProduct == true ? 
        <ProductSideModal product={selected} open={open} onClose={() => setOpen(false)} /> 
        : 
        <InventorySideModal product={selected} open={open} onClose={() => setOpen(false)} />}

      <EditProductForm
        key={editing?.id}
        product={editing}
        open={editOpen}
        onClose={() => setEditOpen(false)}
        onSaved={() => {
          setEditOpen(false);
          onChanged?.();
        }}
      />

      <DeleteForm
        key={deleting?.id}
        product={deleting}
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onConfirm={async () => {
          if (!deleting) return;
          try {
            await productsApi.deactivate(deleting.id);
            setDeleteOpen(false);
            onChanged?.();
          } catch (e) {
            alert((e as Error).message);
          }
        }}
      />
      </>
  );
}
