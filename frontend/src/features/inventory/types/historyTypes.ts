
export type AdjustmentType = "increase" | "decrease" | "set";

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
};

export type HistoryFilters = {
  search: string;
  type: AdjustmentType | "";
  from: string;
  to: string;
};