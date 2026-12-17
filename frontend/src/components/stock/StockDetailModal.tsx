import { ChartLine, CircleAlert } from "lucide-react";
import SideModal from "@/components/modals/SideModal";
import DataTable, { type Column } from "@/components/ui/DataTable";
import StockChip from "./StockChip";
import type { StockAlert } from "@/types/stockalert";
import { ALERT_STATUS_LABEL } from "@/services/stockAlertFilters";
import { formatOrdinalDateTime } from "@/lib/format";
import LimitedData from "./LimitedData";

type HistoryRow = { event: string; time: string };

const historyColumns: Column<HistoryRow>[] = [
  { header: "Event", render: (r) => r.event, className: "w-2/3" },
  { header: "Time", render: (r) => r.time },
];

const LEGEND = [
  { color: "bg-error-container", label: "Out of stock · 0 units" },
  {
    color: "bg-warning-container",
    label: "Low stock · at or below reorder point",
  },
  { color: "bg-safe-container", label: "Normal stock · up to limit" },
  { color: "bg-primary-container", label: "Overstock · above limit" },
  {
    color: "border border-dashed border-outline",
    label: "Limit unknown · no forecast available",
  },
];

const card =
  "rounded-xl border border-outline-variant bg-surface-container-low";
const cardTitle =
  "flex items-center gap-2 border-b border-outline-variant bg-surface-container-high px-4 py-2 font-medium";

type StockDetailModalProps = {
  alert: StockAlert | null;
  open: boolean;
  onClose: () => void;
};

export default function StockDetailModal({
  alert,
  open,
  onClose,
}: StockDetailModalProps) {
  const reorderAt = alert?.reorderAt ?? "—";
  const history: HistoryRow[] = alert
    ? [
        {
          event: `${ALERT_STATUS_LABEL[alert.status]} alert created`,
          time: formatOrdinalDateTime(alert.createdAt),
        },
      ]
    : [];

  return (
    <SideModal open={open} onClose={onClose} title={alert?.productName ?? ""}>
      {alert && (
        <div className="flex flex-col gap-5">
          {/* Header */}
          <div className="flex flex-col items-start gap-3">
            <p className="text-sm text-on-surface-variant">SKU {alert.sku}</p>
            <div className="flex items-center gap-2">
              <StockChip status={alert.status} />
              {alert.limitedData && <LimitedData />}
            </div>
          </div>

          {/* Metrics */}
          <section className={card}>
            <h2 className={cardTitle}>
              <ChartLine size={18} /> Metrics
            </h2>
            <dl className="flex flex-col gap-3 p-4">
              <div className="flex justify-between">
                <dt>
                  On hand{" "}
                  <span className="text-xs text-on-surface-variant">
                    · units
                  </span>
                </dt>
                <dd className="font-semibold">{alert.units}</dd>
              </div>
              <div className="flex justify-between">
                <dt>
                  Reorder at{" "}
                  <span className="text-xs text-on-surface-variant">
                    · units · saved
                  </span>
                </dt>
                <dd className="font-semibold">{reorderAt}</dd>
              </div>
              <div className="flex justify-between">
                <dt>
                  Overstock limit{" "}
                  <span className="text-xs text-on-surface-variant">
                    · Forecast × 1.2
                  </span>
                </dt>
                <dd className="font-semibold">0</dd>
              </div>
            </dl>
          </section>

          {/* Forecast */}
          <section className={card}>
            <h2 className={cardTitle}>
              <ChartLine size={18} /> Forecast next month
            </h2>
            <p className="p-4">
              <span className="text-2xl font-semibold">0</span>{" "}
              <span className="text-xs text-on-surface-variant">
                units · valid forecast
              </span>
            </p>
          </section>

          {/* Gauge */}
          <section className="flex flex-col gap-3">
            <h2 className="text-lg font-semibold">Where stock sits</h2>
            <div className="px-2">
              <p className="ml-[13%] w-fit text-center text-xs font-semibold">
                {alert.units} units
                <br />▼
              </p>
              <div className="flex h-2 overflow-hidden rounded-full">
                <div className="w-[5%] bg-error-container" />
                <div className="w-[20%] bg-warning-container" />
                <div className="w-[60%] bg-safe-container" />
                <div className="w-[15%] bg-primary-container" />
              </div>
              <div className="mt-1 flex justify-between text-xs">
                <span>0</span>
                <span>T = {reorderAt}</span>
                <span>Limit 120</span>
              </div>
            </div>

            <div className={`${card} flex flex-col gap-2 p-3 text-xs`}>
              <p className="font-semibold">How to read the gauge</p>
              <p>▼ Current stock: units on hand</p>
              <p>T = {reorderAt}: low-stock threshold</p>
              <p>Limit 120: maximum recommended stock of 120 units</p>
              <ul className="grid grid-cols-2 gap-1">
                {LEGEND.map((l) => (
                  <li key={l.label} className="flex items-center gap-2">
                    <span
                      className={`h-2 w-4 shrink-0 rounded-sm ${l.color}`}
                    />
                    {l.label}
                  </li>
                ))}
              </ul>
            </div>
          </section>

          {/* Why this status */}
          <section className="flex gap-2 rounded-xl border-l-4 border-on-warning-container bg-warning-container p-3 text-on-warning-container">
            <CircleAlert size={18} className="mt-0.5 shrink-0" />
            <div className="text-sm">
              <p className="font-semibold">
                Why {ALERT_STATUS_LABEL[alert.status]}?
              </p>
              <p>
                You have {alert.units} units on hand. Your reorder threshold is{" "}
                {reorderAt}.
              </p>
            </div>
          </section>

          {/* History (reuses the app's table) */}
          <section className="flex flex-col gap-2">
            <h2 className="font-semibold">History</h2>
            <DataTable
              columns={historyColumns}
              data={history}
              getRowKey={(r) => r.event}
            />
          </section>

          <div className="flex justify-between">
            <button type="button" className="button-small">
              Open inventory history
            </button>
            <button
              type="button"
              className="button-small bg-primary text-white"
            >
              Adjust Stock
            </button>
          </div>
        </div>
      )}
    </SideModal>
  );
}
