import { CircleAlert } from "lucide-react";

export default function LimitedData() {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-md border border-dashed border-outline px-3 py-1 text-on-surface">
      <CircleAlert size={16} />
      Limited data
    </span>
  );
}
