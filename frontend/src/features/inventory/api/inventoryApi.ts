import { api } from "../../../lib/http";
import { productsApi } from "../../product/api/productsApi";
import type { ProductId } from "../../product/types/types";
import { gMVNImageUrl } from "../../../assets/mockData";
import type { AdjustmentType, HistoryQuery } from "../types/historyTypes";
import type { InventoryHistoryRow } from "../types/historyTypes";
import type { StockedProduct } from "../types/listingTypes";

const BASE = "/api/v1/inventory";

type ApiInventoryItem = {
  product_id: ProductId;
  shop_id: string;
  stock_quantity: number;
  updated_at: string;
};

type ApiAdjustment = {
  adjustment_id: string;
  product_id: ProductId;
  product_name: string | null;
  sku: string | null;
  adjustment_type: AdjustmentType;
  previous_quantity: number;
  quantity_change: number;
  new_quantity: number;
  created_at: string;
  reason: string;
};

type AdjustmentPayload = {
  adjustment_type: AdjustmentType;
  quantity: number;
  reason: string;
};

function toHistoryRow(a: ApiAdjustment): InventoryHistoryRow {
  return {
    id: a.adjustment_id,
    productId: a.product_id,
    productName: a.product_name ?? "—",
    imageUrl: gMVNImageUrl,
    sku: a.sku ?? "—",
    type: a.adjustment_type,
    previous: a.previous_quantity,
    changed: a.quantity_change,
    current: a.new_quantity,
    dateTime: a.created_at,
    reason: a.reason
  };
}

export const inventoryApi = {
  getStock: (productId: ProductId, signal?: AbortSignal) =>
    api.get<ApiInventoryItem>(`${BASE}/${productId}`, signal),

  adjust: (productId: ProductId, data: AdjustmentPayload) =>
    api.post<unknown>(`${BASE}/${productId}/adjustments`, data),

  // The listing page: every product joined with its stock level
  async listStocked(signal?: AbortSignal): Promise<StockedProduct[]> {
    const [products, items] = await Promise.all([
      productsApi.list(signal),
      api.get<ApiInventoryItem[]>(BASE, signal),
    ]);
    const stockById = new Map(items.map((i) => [i.product_id, i.stock_quantity]));
    return products.map((p) => ({ ...p, stock: stockById.get(p.id) ?? 0 }));
  },

  // One page of history. The API has no total, so we ask for one extra row:
  // if it comes back, there is a next page.
  async history(
    f: HistoryQuery,
    page: number,
    pageSize: number,
    signal?: AbortSignal,
  ): Promise<{ rows: InventoryHistoryRow[]; hasNext: boolean }> {
    const query = new URLSearchParams({
      sort_order: "desc",
      limit: String(pageSize + 1),
      offset: String((page - 1) * pageSize),
    });
    if (f.productId) {
      if (!/^[1-9][0-9]{0,18}$/.test(f.productId) ||
          BigInt(f.productId) > 9223372036854775807n) {
        throw new Error("This product link is invalid. Open the product's history from the inventory list.");
      }
      query.set("product_id", f.productId);
    }
    if (f.search.trim()) query.set("search", f.search.trim());
    if (f.type) query.set("adjustment_type", f.type);
    if (f.from) query.set("start_date", new Date(`${f.from}T00:00:00`).toISOString());
    if (f.to) query.set("end_date", new Date(`${f.to}T23:59:59.999`).toISOString());

    const items = await api.get<ApiAdjustment[]>(`${BASE}/adjustments?${query}`, signal);
    return {
      rows: items.slice(0, pageSize).map(toHistoryRow),
      hasNext: items.length > pageSize,
    };
  },
};
