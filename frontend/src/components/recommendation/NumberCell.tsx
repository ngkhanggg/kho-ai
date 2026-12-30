import { formatNumber } from "@/lib/format";

// Right-aligned number; a missing value says so instead of showing 0 or a blank
export default function NumberCell({
  value,
  missingLabel,
}: {
  value: number | null;
  missingLabel: string;
}) {
  return (
    <span className={`block truncate pr-1 text-right ${value === null ? "text-on-surface-variant" : ""}`}>
      {value === null ? missingLabel : formatNumber(value)}
    </span>
  );
}
