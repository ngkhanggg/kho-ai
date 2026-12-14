import { Minus, Plus } from "lucide-react";
import { useState } from "react";

type QuantityStepperProps = {
  value: number;
  onChange: (value: number) => void;
  min?: number;
  max?: number;
};

export default function QuantityStepper({
  value,
  onChange,
  min = 1,
  max = Infinity,
}: QuantityStepperProps) {
  const [draft, setDraft] = useState<string | null>(null);
  const clamp = (n: number) => Math.min(Math.max(n, min), max);

  const stepperBtn =
    "flex h-9 w-9 items-center justify-center enabled:cursor-pointer enabled:hover:bg-surface-container disabled:opacity-40";

  return (
    <div className="inline-flex items-center overflow-hidden rounded-lg border border-outline-variant">
      <button
        type="button"
        aria-label="Decrease quantity"
        className={stepperBtn}
        disabled={value <= min}
        onClick={() => onChange(clamp(value - 1))}
      >
        <Minus size={16} />
      </button>
      <input
        type="text"
        inputMode="numeric"
        aria-label="Quantity"
        className="h-9 w-12 border-x border-outline-variant bg-transparent text-center"
        value={draft ?? String(value)}
        onChange={(e) => {
          const digits = e.target.value.replace(/\D/g, "");
          if (digits === "") return setDraft("");
          const next = clamp(Number(digits));
          setDraft(String(next));
          onChange(next);
        }}
      />
      <button
        type="button"
        aria-label="Increase quantity"
        className={stepperBtn}
        disabled={value >= max}
        onClick={() => onChange(clamp(value + 1))}
      >
        <Plus size={16} />
      </button>
    </div>
  );
}
