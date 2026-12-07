import type { Product } from "../../product/types/types";

export type StockStatus = "Normal" | "Low";

export type ListingFilters = {
  search: string;
  category: string;
  stockStatus: StockStatus | "";
};

// The listing shows the same product the product page does, plus its stock level
export type StockedProduct = Product & { stock: number };
