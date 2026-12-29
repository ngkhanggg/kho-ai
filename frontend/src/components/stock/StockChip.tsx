import {
  ArrowDown,
  ArrowUp,
  ChartLine,
  CircleCheck,
  CircleHelp,
  CircleX,
} from "lucide-react";
import type { AlertStatus } from "@/types/stockalert";

const CHIPS = {
  OutOfStock: {
    label: "Out of stock",
    Icon: CircleX,
    className:
      "bg-error-container border-on-error-container text-on-error-container",
  },
  Low: {
    label: "Low stock",
    Icon: ArrowDown,
    className:
      "bg-warning-container border-on-warning-container text-on-warning-container",
  },
  OverStock: {
    label: "Overstock",
    Icon: ArrowUp,
    className:
      "bg-primary-container border-on-primary-container text-on-primary-container",
  },
  InStock: {
    label: "In stock",
    Icon: CircleCheck,
    className:
      "bg-safe-container border-on-safe-container text-on-safe-container",
  },
  NoForecast: {
    label: "No forecast",
    Icon: ChartLine,
    className: "border-outline text-on-surface",
  },
  Unknown: {
    label: "Unknown",
    Icon: CircleHelp,
    className: "border-outline text-on-surface",
  },
};

export default function StockChip({ status }: { status: AlertStatus }) {
  const { label, Icon, className } = CHIPS[status];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-3xl border px-4 py-1 ${className}`}
    >
      <Icon size={16} />
      {label}
    </span>
  );
}
