import { request } from "../product/products";

const BASE = "/api/v1/inventory";

export type ApiAdjustmentType = "increase" | "decrease" | "set";

export type InventoryItem = {
  product_id: string;
  shop_id: string;
  stock_quantity: number;
  updated_at: string;
};

export const inventoryApi = {
  list: () => request<InventoryItem[]>(BASE),
  getStock: (productId: string) =>
    request<InventoryItem>(`${BASE}/${productId}`),
  adjust: (
    productId: string,
    data: { adjustment_type: ApiAdjustmentType; quantity: number; reason: string }
  ) =>
    request<unknown>(`${BASE}/${productId}/adjustments`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
};