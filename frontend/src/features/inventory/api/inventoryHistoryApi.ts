import { toApiError } from "../../../lib/apiErrors";
import type { HistoryFilters } from "../historyFilters";
import { gMVNImageUrl } from "../mockData";


// Mapping transaction/adjustment type
export type AdjustmentType = "increase" | "decrease" | "set";

export const typeOptions: { value: AdjustmentType; label: string }[] = [
  { value: "increase", label: "Stock In" },
  { value: "decrease", label: "Stock Out" },
  { value: "set", label: "Stock Correction" },
];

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

type AdjustmentApi = {
  adjustment_id: string;
  product_id: string;
  product_name: string | null;
  sku: string | null;
  adjustment_type: AdjustmentType;
  previous_quantity: number;
  quantity_change: number;
  new_quantity: number;
  // reason: string;
  created_at: string;
};

export async function fetchInventoryHistory(
  f: HistoryFilters, page: number, pageSize: number, signal?: AbortSignal,
): Promise<AdjustmentApi[]> {
  const query = new URLSearchParams({
    sort_order: "desc",
    limit: String(pageSize + 1),
    offset: String((page - 1) * pageSize),
  });

  if (f.search.trim()) query.set("search", f.search.trim());
  if (f.type) query.set("adjustment_type", f.type);
  if (f.from) query.set("start_date", new Date(`${f.from}T00:00:00`).toISOString());
  if (f.to) query.set("end_date", new Date(`${f.to}T23:59:59.999`).toISOString());

  const res = await fetch(`/api/v1/inventory/adjustments?${query}`, {
    credentials: "same-origin",
    signal,
  });
  if (!res.ok) throw await toApiError(res);
  return res.json();
}

export function toHistoryRow(a: AdjustmentApi): InventoryHistoryRow {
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
  };
}