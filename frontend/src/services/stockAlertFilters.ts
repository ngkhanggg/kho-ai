import type { Option } from "@/components/ui/FilterBar";
import type {
  AlertStatus,
  StockAlert,
  StockAlertFilters,
} from "@/types/stockalert";

export const emptyStockAlertFilters: StockAlertFilters = {
  search: "",
  status: "",
};

export const ALERT_STATUS_LABEL: Record<AlertStatus, string> = {
  OutOfStock: "Out of stock",
  Low: "Low stock",
  OverStock: "Overstock",
};

export const ALERT_STATUS_OPTIONS: Option<AlertStatus>[] = (
  Object.keys(ALERT_STATUS_LABEL) as AlertStatus[]
).map((value) => ({ value, label: ALERT_STATUS_LABEL[value] }));

export function filterStockAlerts(
  alerts: StockAlert[],
  f: StockAlertFilters,
): StockAlert[] {
  const q = f.search.trim().toLowerCase();
  return alerts.filter(
    (a) =>
      (!q ||
        a.productName.toLowerCase().includes(q) ||
        a.sku.toLowerCase().includes(q)) &&
      (!f.status || a.status === f.status),
  );
}
