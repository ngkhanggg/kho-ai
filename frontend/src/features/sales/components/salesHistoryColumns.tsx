import type { Column } from "../../../components/DataTable";
import { formatOrdinalDateTime, formatNumber } from "../../../lib/format";
import type { SaleSummaryRow } from "../types/historyTypes";

export const historyColumns: Column<SaleSummaryRow>[] = [
  { header: "Transaction ID", render: (r) => r.id, className: "w-[25%]" },
  { header: "Transaction Date", render: (r) => formatOrdinalDateTime(r.date), className: "w-[25%]" },
  { header: "Number of Items", render: (r) =>  r.itemCount, className: "w-[25%]" },
  { header: "Total Sale Amount", render: (r) => formatNumber(r.total), className: "w-[25%]" },
];
