import type { Field } from "../../../components/DetailSideModal";
import StatusChip from "../../../components/StatusChip";
import { isActive } from "../services/productFilters";
import type { Product } from "../types/types";

export const productDetailFields: Field<Product>[] = [
  { label: "SKU", render: (p) => p.sku },
  { label: "Price", render: (p) => `${p.price} VND` },
  { label: "Category", render: (p) => p.cat },
  {
    label: "Status",
    render: (p) =>
      isActive(p) ? (
        <StatusChip tone="safe">Active</StatusChip>
      ) : (
        <StatusChip tone="error">Inactive</StatusChip>
      ),
  },
  { label: "Description", render: (p) => p.description || "—" },
];
