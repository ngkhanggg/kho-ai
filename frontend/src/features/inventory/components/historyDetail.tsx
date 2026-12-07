import type { Field } from "../../../components/DetailSideModal";
import { formatDateTime } from "../../../lib/format";
import { ADJUSTMENT_LABEL } from "../services/adjustment";
import type { InventoryHistoryRow } from "../types/historyTypes";

export const historyDetailFields: Field<InventoryHistoryRow>[] = [
  { label: "Product Name", render: (r) => r.productName },
  { label: "SKU", render: (r) => r.sku },
  { label: "Type", render: (r) => ADJUSTMENT_LABEL[r.type] },
  { label: "Previous", render: (r) => r.previous },
  { label: "Changed", render: (r) => (r.changed > 0 ? `+${r.changed}` : r.changed) },
  { label: "Current", render: (r) => r.current },
  { label: "Date & Time", render: (r) => formatDateTime(r.dateTime) },
  { label: "Reason", render: (r) => r.reason || "—" },
];
