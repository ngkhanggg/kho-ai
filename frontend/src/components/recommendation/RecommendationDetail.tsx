import type { ReactNode } from "react";
import LimitedDataTag from "@/components/recommendation/LimitedDataTag";
import { formatNumber, formatPeriod, formatPeriodMonth } from "@/lib/format";
import { REASON_LABEL } from "@/services/recommendation";
import type { Recommendation } from "@/types/recommendation";

function messages(r: Recommendation, period: string): string[] {
  if (r.status === "unavailable") {
    return ["Recommendation unavailable.", ...(r.reason ? [`${REASON_LABEL[r.reason]}.`] : [])];
  }

  // These messages are hardcoded, might be discarded or kept based on further decisions.
  const lines: string[] = [];
  if (r.suggested === 0) {
    lines.push(
      `No stock needed. Your ${formatNumber(r.stock)} in stock already covers the forecast and safety stock.`,
    );
  }
  if (r.limitedData) {
    lines.push(
      "This product has a short sales history, so the forecast may be less accurate.",
    );
  }
  if (lines.length === 0) {
    lines.push(
      `You have ${formatNumber(r.stock)} in stock. ${formatPeriodMonth(period)} demand is forecast at ${formatNumber(r.demand)}, and safety stock keeps ${formatNumber(r.safetyStock)} extra.`,
    );
  }
  return lines;
}

function SumRow({
  label,
  tag,
  value,
  sign = "",
  missingLabel,
}: {
  label: string;
  tag?: ReactNode; // beside the label
  value: number | null;
  sign?: string;
  missingLabel: string;
}) {
  return (
    <div className="flex items-center justify-between">
      <dt className="flex items-center gap-3">
        {label}
        {tag}
      </dt>
      {value === null ? (
        <dd className="text-on-surface-variant">{missingLabel}</dd>
      ) : (
        <dd className="text-2xl font-semibold">
          {sign}
          {formatNumber(value)}
        </dd>
      )}
    </div>
  );
}

// How the suggested quantity was reached. Every number comes from the API; nothing is recomputed here.
export default function RecommendationDetail({
  item,
  period,
}: {
  item: Recommendation;
  period: string;
}) {
  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap gap-x-8 gap-y-1 text-sm">
        <span>SKU {item.sku}</span>
        <span>Forecast for {formatPeriod(period)}</span>
      </div>

      <div className="flex flex-col gap-2 rounded-lg border border-outline-variant bg-surface-container-highest p-4">
        {messages(item, period).map((line) => (
          <p key={line}>{line}</p>
        ))}
      </div>

      <dl className="flex flex-col gap-4">
        <SumRow
          label="Forecast Demand"
          tag={item.status === "available" && item.limitedData && <LimitedDataTag />}
          value={item.demand}
          missingLabel="No forecast"
        />
        <SumRow label="Safety Stock" value={item.safetyStock} sign="+ " missingLabel="Not recorded" />
        <SumRow label="Current Stock" value={item.stock} sign="− " missingLabel="Not recorded" />
        <div className="flex items-center justify-between border-t-2 border-secondary pt-4">
          <dt className="font-semibold">Suggested Quantity</dt>
          {item.status === "available" ? (
            <dd className="text-2xl font-semibold text-primary">{formatNumber(item.suggested)}</dd>
          ) : (
            <dd className="text-on-surface-variant">Unavailable</dd>
          )}
        </div>
      </dl>
    </div>
  );
}
