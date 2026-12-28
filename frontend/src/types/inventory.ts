import type { Product } from "@/types/product";

export type AdjustmentType = "increase" | "decrease" | "set";
export type HistoryQuery = HistoryFilters & { productId: string };
export type StockStatus = "Normal" | "Low";

export type InventoryHistoryRow = {
  id: string;
  productId: string;
  productName: string;
  imageUrl: string;
  sku: string;
  type: AdjustmentType;
  previous: number;
  changed: number;
  current: number;
  dateTime: string;
  reason: string;
};

export type HistoryFilters = {
  search: string;
  type: AdjustmentType | "";
  from: string;
  to: string;
};

export type ListingFilters = {
  search: string;
  category: string;
  stockStatus: StockStatus | "";
};

// The listing shows the same product the product page does, plus its stock level
export type StockedProduct = Product & { stock: number };
