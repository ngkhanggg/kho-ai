import type { Product } from "../../product/types/types";

// The URL contract between "See History" (writes it) and the History page (reads it).
// Keep the param names in ONE place.
export const PRODUCT_PARAM = "product"; // exact product ID
export const NAME_PARAM = "name"; // only for the "Showing history for ..." label

export const historyPathFor = (product: Pick<Product, "id" | "name">) =>
  `/inventory/history?${new URLSearchParams({
    [PRODUCT_PARAM]: product.id,
    [NAME_PARAM]: product.name,
  })}`;
