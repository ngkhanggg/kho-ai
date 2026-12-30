import LimitedDataTag from "@/components/recommendation/LimitedDataTag";
import { formatNumber } from "@/lib/format";
import { REASON_LABEL } from "@/services/recommendation";
import type { Recommendation } from "@/types/recommendation";

export default function SuggestedQuantityCell({ item }: { item: Recommendation }) {
  if (item.status === "unavailable") {
    return (
      <div className="flex flex-col text-on-surface-variant">
        <span className="truncate text-sm">Recommendation unavailable</span>
        {item.reason && <span className="truncate text-xs">{REASON_LABEL[item.reason]}</span>}
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-0.5">
      <span className="truncate">
        <strong className="text-lg/6 font-semibold">{formatNumber(item.suggested)}</strong>
        {item.suggested === 0 && <span className="text-sm"> (No stock needed)</span>}
      </span>
      {item.limitedData && <LimitedDataTag />}
    </div>
  );
}
