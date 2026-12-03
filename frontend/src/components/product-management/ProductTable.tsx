import { Ellipsis } from "lucide-react";
import type { Product } from "../../features/product-management/types";
import ActiveChip from "./chips/ActiveChip";
import InActiveChip from "./chips/InActiveChip";
import { useLocation, useSearchParams } from "react-router-dom";
import TablePagination from "./TablePagination";
import ProductSideModal from "./ProductSideModal";
import { useEffect, useState } from "react";
import InventorySideModal from "../inventory/InvetorySideModal";

const ITEM_PER_PAGE = 10;

export default function ProductTable({ products }: { products: Product[] }) {
  const [selected, setSelected] = useState<Product | null>(null);
  const [open, setOpen] = useState(false);

  const [searchParams] = useSearchParams();
  const location = useLocation();
  const currentPath = location.pathname;

  const isProduct = currentPath === "/products";

  const page = Number(searchParams.get("page")) || 1;
  const totalPages = Math.ceil(products.length / ITEM_PER_PAGE);

  const start = (page - 1) * ITEM_PER_PAGE;
  const pageItems = products.slice(start, start + ITEM_PER_PAGE);

  function openProduct(product: Product) {
    setSelected(product);
    setOpen(true);
  }

  useEffect(() => {
    console.log(currentPath);
  }, []);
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
            <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              Unit Price
            </th>
            <th className="p-4 w-[14%] text-on-surface-variant font-normal">
              Product Status
            </th>
            <th className="p-4 w-[5%]"></th>
          </tr>
        </thead>

        <tbody>
          {pageItems.map((product, i) => (
            <tr
              key={product.sku}
              className={
                i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"
              }
            >
              <td className="p-2">
                <div className="flex items-center gap-2">
                  <img
                    src={product.img}
                    alt=""
                    className="w-8 h-8 rounded-lg"
                  />
                  <span
                    className="cursor-pointer"
                    onClick={() => openProduct(product)}
                  >
                    {product.name} {i + 1}{" "}
                  </span>
                </div>
              </td>
              <td className="p-2">{product.sku}</td>
              <td className="p-2">{product.cat}</td>
              <td className="p-2">{product.price}</td>
              <td className="p-2">
                {product.status.trim().toLowerCase() === "active" ? (
                  <ActiveChip />
                ) : (
                  <InActiveChip />
                )}
              </td>
              <td className="p-2">
                <Ellipsis />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <TablePagination page={page} totalPages={totalPages} />

      {isProduct && (
        <ProductSideModal
          product={selected}
          open={open}
          onClose={() => setOpen(false)}
        />
      )}

      {!isProduct && (
        <InventorySideModal
          product={selected}
          open={open}
          onClose={() => setOpen(false)}
        />
      )}
    </>
  );
}
