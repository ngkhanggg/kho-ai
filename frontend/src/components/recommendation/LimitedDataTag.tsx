import { Info } from "lucide-react";

export default function LimitedDataTag() {
  return (
    <span className="inline-flex w-fit items-center gap-1 rounded-sm border border-dashed border-outline px-1.5 py-0.5 text-xs text-on-surface-variant">
      <Info size={14} aria-hidden="true" />
      Limited data
    </span>
  );
}
