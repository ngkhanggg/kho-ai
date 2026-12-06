import { useEffect, useState } from "react";
import { Check, X } from "lucide-react";
import DimmedCover from "../../../components/DimmedCover";
import type { Product } from "../../product/types/types";
import { type ApiAdjustmentType, inventoryApi } from "../inventory";


type AdjustStockFormProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
  onSaved?: () => void;
};

type AdjustType = "in" | "out" | "correction";

const TYPES: { value: AdjustType; label: string }[] = [
  { value: "in", label: "Stock In" },
  { value: "out", label: "Stock Out" },
  { value: "correction", label: "Stock Correction" },
];

const API_TYPE: Record<AdjustType, ApiAdjustmentType> = {
  in: "increase",
  out: "decrease",
  correction: "set",
};

const inputClass = "w-full rounded-xl bg-surface-container-highest p-4";

export default function AdjustStockForm({ product, open, onClose, onSaved }: AdjustStockFormProps) {
  const [step, setStep] = useState<1 | 2>(1);
  const [type, setType] = useState<AdjustType>("in");
  const [quantity, setQuantity] = useState(0);
  const [note, setNote] = useState("");
  const [stock, setStock] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!open || !product) return;
    let cancelled = false;
    setStock(null);
    inventoryApi
      .getStock(product.id)
      .then((s) => !cancelled && setStock(s.stock_quantity))
      .catch((e) => !cancelled && setError((e as Error).message));
    return () => {
      cancelled = true;
    };
  }, [open, product?.id]);

  const current = stock ?? 0;
  const typeLabel = TYPES.find((t) => t.value === type)!.label;
  const delta =
    type === "in" ? quantity : type === "out" ? -quantity : quantity - current;
  const resulting = current + delta;
  const valid =
    stock !== null &&
    (type === "correction" ? quantity >= 0 : quantity > 0) &&
    resulting >= 0;

  function handleClose() {
    setStep(1);
    setType("in");
    setQuantity(0);
    setNote("");
    setError("");
    onClose();
  }

  function handleNext(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (valid) setStep(2);
  }

  async function handleSave() {
    if (!product) return;
    setSaving(true);
    try {
      await inventoryApi.adjust(product.id, {
        adjustment_type: API_TYPE[type],
        quantity,
        reason: note,
      });
      onSaved?.();
      handleClose();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <DimmedCover open={open} onClick={handleClose} />

      <div
        className={`fixed left-1/2 top-1/2 z-50 w-full max-w-4xl max-h-[90vh] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-2xl bg-surface-container-low p-8 shadow-xl transition duration-300 flex flex-col gap-8 ${
          open ? "opacity-100 scale-100" : "opacity-0 scale-95 pointer-events-none"
        }`}
      >
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">
            {step === 1 ? "Adjust Stock" : "Confirm Adjustment"}
          </h1>
          <button type="button" onClick={handleClose}>
            <X size={32} />
          </button>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-white">
              {step === 1 ? "1" : <Check size={20} />}
            </span>
            Adjust Stock
          </div>
          <div className="h-px flex-1 bg-outline" />
          <div className={`flex items-center gap-3 ${step === 1 ? "opacity-40" : ""}`}>
            <span
              className={`flex h-10 w-10 items-center justify-center rounded-full ${
                step === 2 ? "bg-primary text-white" : "border"
              }`}
            >
              2
            </span>
            Confirm Adjustment
          </div>
        </div>

        <div className="grid grid-cols-[2fr_1fr] gap-12">
          {step === 1 ? (
            <form onSubmit={handleNext} className="flex flex-col gap-6">
              <div className="flex flex-col gap-2">
                <label>Product Name (read-only)</label>
                <input className={inputClass} type="text" disabled value={product?.name ?? ""} />
              </div>

              <div className="flex flex-col gap-2">
                <label>Current Stock (read-only)</label>
                <input className={inputClass} type="text" disabled value={stock ?? "..."} />
              </div>

              <div className="flex flex-col gap-2">
                <label>Adjustment Type*</label>
                <div className="flex gap-3">
                  {TYPES.map((t) => (
                    <button
                      key={t.value}
                      type="button"
                      onClick={() => setType(t.value)}
                      className={`rounded-xl border px-5 py-3 ${
                        type === t.value ? "bg-inverse-surface text-white" : ""
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <label>Quantity*</label>
                <div className="flex gap-3">
                  <input
                    className={`${inputClass} flex-1`}
                    type="number"
                    min={0}
                    step={1}
                    value={quantity}
                    onChange={(e) =>
                      setQuantity(Math.max(0, Math.floor(Number(e.target.value))))
                    }
                  />
                  <button
                    type="button"
                    onClick={() => setQuantity((q) => q + 1)}
                    className="flex h-14 w-14 items-center justify-center rounded-xl border"
                  >
                    +
                  </button>
                  <button
                    type="button"
                    onClick={() => setQuantity((q) => Math.max(0, q - 1))}
                    className="flex h-14 w-14 items-center justify-center rounded-xl border"
                  >
                    −
                  </button>
                </div>
                <span className="text-sm">
                  {resulting < 0
                    ? "Stock can't go below 0"
                    : type === "correction"
                    ? "Enter the new stock quantity"
                    : "Enter a number higher than 0"}
                </span>
              </div>

              <div className="flex flex-col gap-2">
                <label>Reason/Note</label>
                <textarea
                  className={`${inputClass} min-h-32 resize-none`}
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                />
              </div>

              {error && <p className="text-red-600">{error}</p>}

              <div className="flex justify-end gap-4">
                <button type="button" onClick={handleClose} className="rounded-xl border px-8 py-4">
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={!valid}
                  className="rounded-xl bg-primary px-8 py-4 text-white disabled:opacity-40"
                >
                  Next
                </button>
              </div>
            </form>
          ) : (
            <div className="flex flex-col gap-6">
              <span className="font-semibold">Details</span>
              <div className="grid grid-cols-[1fr_2fr] gap-x-6 gap-y-8">
                <span>Product Name</span>
                <span className="break-words font-medium">{product?.name}</span>

                <span>Note</span>
                <span className="break-words font-medium">{note || "—"}</span>
              </div>
            </div>
          )}

          <aside className="flex flex-col gap-4 self-start">
            <span className="font-semibold">Quantity Summary</span>

            <div className="flex justify-between border-b pb-4">
              <span>Current Stock</span>
              <span>{stock ?? "..."}</span>
            </div>

            <div className="flex justify-between border-b pb-4">
              <span>Adjustment ({typeLabel})</span>
              <span>
                {delta > 0 ? "+" : ""}
                {delta}
              </span>
            </div>

            <div className="flex justify-between text-primary">
              <span>Resulting Stock</span>
              <span>{resulting}</span>
            </div>
          </aside>
        </div>

        {step === 2 && (
          <>
            {error && <p className="text-red-600">{error}</p>}
            <div className="flex justify-end gap-4">
              <button type="button" onClick={handleClose} className="rounded-xl border px-8 py-4">
                Cancel
              </button>
              <button
                type="button"
                disabled={saving}
                onClick={handleSave}
                className="rounded-xl bg-primary px-8 py-4 text-white disabled:opacity-40"
              >
                {saving ? "Saving..." : "Save"}
              </button>
            </div>
          </>
        )}
      </div>
    </>
  );
}