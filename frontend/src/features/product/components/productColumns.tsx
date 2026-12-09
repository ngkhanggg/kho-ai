import { Ellipsis } from "lucide-react";
import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import StatusChip from "../../../components/StatusChip";
import { isActive } from "../services/productFilters";
import type { Product } from "../types/types";

export const productCol: Column<Product> = {
  header: "Product",
  render: (p) => (
    <ProductCell name={p.name} imageUrl={`/api/v1/products/${p.id}/image`} />
  ),
  className: "w-[26%]",
};
export const skuCol: Column<Product> = {
  header: "SKU",
  render: (p) => p.sku,
  className: "w-[14%]",
};
export const categoryCol: Column<Product> = {
  header: "Category",
  render: (p) => p.cat,
  className: "w-[14%]",
};

export const productStatusCol: Column<Product> = {
  header: "Status",
  render: (p) =>
    isActive(p) ? (
      <StatusChip tone="safe">Active</StatusChip>
    ) : (
      <StatusChip tone="error">Inactive</StatusChip>
    ),
  className: "w-[14%]",
};

type ProductActions = {
  onEdit: (p: Product) => void;
  onArchive: (p: Product) => void;
};

function ProductMenu({ product, onEdit, onArchive }: ProductActions & { product: Product }) {
  return (
    // stopPropagation: choosing an action must not also open the row's detail panel
    <div className="relative h-8 w-8" onClick={(e) => e.stopPropagation()}>
      <select
        aria-label={`Actions for ${product.name}`}
        className="absolute inset-0 h-full w-full cursor-pointer appearance-none opacity-0"
        value=""
        onChange={(e) => {
          if (e.target.value === "edit") onEdit(product);
          if (e.target.value === "archive") onArchive(product);
        }}
      >
        <option value="" disabled hidden></option>
        <option value="edit">Edit</option>
        <option value="archive">Archive</option>
      </select>
      <Ellipsis className="pointer-events-none" />
    </div>
  );
}

export const productColumns = (actions: ProductActions): Column<Product>[] => [
  productCol,
  skuCol,
  categoryCol,
  { header: "Unit Price", render: (p) => p.price, className: "w-[14%]" },
  productStatusCol,
  {
    header: "",
    render: (p) => <ProductMenu product={p} {...actions} />,
    className: "w-[5%]",
  },
];
