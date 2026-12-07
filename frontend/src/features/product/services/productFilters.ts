import { type Option, toOptions } from "../../../components/FilterBar";
import type { Product } from "../types/types";

export type ProductStatus = "active" | "inactive";

export type ProductFilters = {
  search: string;
  category: string;
  status: ProductStatus | "";
};

export const emptyProductFilters: ProductFilters = {
  search: "",
  category: "",
  status: "",
};

export const STATUS_OPTIONS: Option<ProductStatus>[] = [
  { value: "active", label: "Active" },
  { value: "inactive", label: "Inactive" },
];

export const isActive = (p: Product) => p.status.trim().toLowerCase() === "active";

// Generic so a list of StockedProduct stays a list of StockedProduct
export function filterProducts<P extends Product>(products: P[], f: ProductFilters): P[] {
  const q = f.search.trim().toLowerCase();
  return products.filter(
    (p) =>
      (!q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q)) &&
      (!f.category || p.cat === f.category) &&
      (!f.status || (isActive(p) ? "active" : "inactive") === f.status),
  );
}

export const categoryOptionsOf = (products: Product[]): Option[] =>
  toOptions(products.map((p) => p.cat));
