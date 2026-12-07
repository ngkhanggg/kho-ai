import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import { formatDateTime } from "../../../lib/format";
import { ADJUSTMENT_LABEL } from "../services/adjustment";
import type { InventoryHistoryRow } from "../types/historyTypes";

export const historyColumns: Column<InventoryHistoryRow>[] = [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[26%]",
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[14%]" },
  { header: "Type", render: (r) => ADJUSTMENT_LABEL[r.type], className: "w-[14%]" },
  { header: "Previous", render: (r) => r.previous, className: "w-[10%]" },
  { header: "Changed", render: (r) => r.changed, className: "w-[10%]" },
  { header: "Current", render: (r) => r.current, className: "w-[10%]" },
  { header: "Date & Time", render: (r) => formatDateTime(r.dateTime), className: "w-[16%]" },
];
