import { InventoryHistoryRow } from "./api/inventoryHistoryApi";
import { AdjustmentType } from "./api/inventoryHistoryApi";

export type HistoryFilters = {
  search: string;
  type: AdjustmentType | "";
  from: string;
  to: string;
};
export const emptyHistoryFilters: HistoryFilters = {
  search: "",
  type: "",
  from: "",
  to: "",
};

export function historyFilters(rows: InventoryHistoryRow[], f: HistoryFilters) {
  const q = f.search.trim().toLowerCase();
  return rows.filter((r) => {
    const day = r.dateTime.slice(0, 10); // same "YYYY-MM-DD" format as <input type="date">
    return (
      (!q || r.productName.toLowerCase().includes(q) || r.sku.includes(q)) &&
      (!f.type || r.type === f.type) &&
      (!f.from || day >= f.from) &&
      (!f.to || day <= f.to)
    );
  });
}
