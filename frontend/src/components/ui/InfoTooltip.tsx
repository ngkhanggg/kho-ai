import { useId, type ReactNode } from "react";
import { Info } from "lucide-react";

// Info icon that explains something on hover or keyboard focus
export default function InfoTooltip({ label, children }: { label: string; children: ReactNode }) {
  const id = useId();

  return (
    <span className="group relative inline-flex">
      <button type="button" aria-label={label} aria-describedby={id} className="cursor-help rounded-full">
        <Info size={20} />
      </button>
      {/* z-30: above the sticky table header */}
      <div
        id={id}
        role="tooltip"
        className="invisible absolute left-full top-1/2 z-30 ml-3 flex w-max max-w-xl -translate-y-1/2 flex-col gap-2 rounded-lg border border-outline bg-surface-container-low px-4 py-3 text-xs text-on-surface group-focus-within:visible group-hover:visible"
      >
        {children}
      </div>
    </span>
  );
}
