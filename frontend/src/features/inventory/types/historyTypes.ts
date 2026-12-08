import type { ProductId } from "../../product/types/types";

export type AdjustmentType = "increase" | "decrease" | "set";

export type InventoryHistoryRow = {
  id: string;
  productId: ProductId;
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

export type HistoryQuery = HistoryFilters & { productId: string };