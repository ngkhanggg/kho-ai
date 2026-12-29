import type { Column } from "@/components/ui/DataTable";
import { formatOrdinalDateTime } from "@/lib/format";
import { ALERT_STATUS_LABEL } from "@/services/stockAlertFilters";
import type { StockAlert } from "@/types/stockalert";
import LimitedData from "./LimitedData";
import StockChip from "./StockChip";

// Status and "Limited data" are plain text for now; badges come later
export const stockAlertColumns: Column<StockAlert>[] = [
  {
    header: <span className="pl-5">Product</span>,
    render: (a) => (
      <div className="flex items-center gap-3">
        {/* Unread dot; invisible on read rows so the names stay aligned */}
        <span
          aria-label={a.read ? undefined : "Unread"}
          className={`h-2 w-2 shrink-0 rounded-full bg-primary ${a.read ? "invisible" : ""}`}
        />
        <span className={`truncate ${a.read ? "" : "font-semibold"}`}>
          {a.productName}
        </span>
      </div>
    ),
    className: "w-[20%]",
  },
  { header: "SKU", render: (a) => a.sku, className: "w-[16%]" },
  {
    header: "Stock status",
    render: (a) => <StockChip status={a.status} />,
    className: "w-[14%]",
  },
  { header: "Units", render: (a) => a.units, className: "w-[9%]" },
  {
    header: "Reorder at",
    render: (a) => a.reorderAt ?? "",
    className: "w-[11%]",
  },
  {
    header: "Limited data",
    render: (a) => (a.limitedData ? <LimitedData /> : ""),
    className: "w-[13%]",
  },
  {
    header: "Date & Time",
    render: (a) => formatOrdinalDateTime(a.createdAt),
    className: "w-[17%]",
  },
];
