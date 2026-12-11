import { useEffect, useState } from "react";
import { Check, X } from "lucide-react";
import Modal from "../../../components/modals/Modal";
import { errorMessage, isAbortError } from "../../../lib/apiErrors";
import type { Product } from "../../product/types/types";
import { inventoryApi } from "../api/inventoryApi";
import { ADJUSTMENT_LABEL, adjustmentOptions } from "../services/adjustment";
import type { AdjustmentType } from "../types/historyTypes";
import { Plus, Minus } from "lucide-react";

type AdjustStockFormProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
  onSaved?: () => void;
};

const MAX_DESC = 255;
const inputClass = "w-full rounded-xl bg-surface-container-highest p-4";
const readOnlyInputClass = "w-full rounded-xl bg-outline-variant p-4 text-on-surface-variant"

export default function AdjustStockForm({ product, open, onClose, onSaved }: AdjustStockFormProps) {
  const [step, setStep] = useState<1 | 2>(1);
  const [type, setType] = useState<AdjustmentType>("increase");
  const [quantityText, setQuantityText] = useState("");
  const [note, setNote] = useState("");
  const [stock, setStock] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const quantity = Math.max(0, Math.floor(Number(quantityText) || 0)); // used for the calculations

  useEffect(() => {
    if (!open || !product) return;
    const controller = new AbortController();
    setStock(null);
    inventoryApi
      .getStock(product.id, controller.signal)
      .then((s) => setStock(s.stock_quantity))
      .catch((e) => {
        if (!isAbortError(e)) setError(errorMessage(e));
      });
    return () => controller.abort();
  }, [open, product?.id]);

  const current = stock ?? 0;
  const typeLabel = ADJUSTMENT_LABEL[type];
  const delta =
    type === "increase" ? quantity : type === "decrease" ? -quantity : quantity - current;
  const resulting = current + delta;
  const valid =
    stock !== null &&
    quantityText !== "" &&
    (type === "set" ? quantity >= 0 : quantity > 0) &&
    note !== "" &&
    resulting >= 0;

  function handleClose() {
    setStep(1);
    setType("increase");
    setQuantityText("");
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
        adjustment_type: type,
        quantity,
        reason: note,
      });
      onSaved?.();
      handleClose();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <Modal open={open} onClose={handleClose} size="lg" className="flex flex-col gap-8">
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
                <input className={readOnlyInputClass} type="text" disabled value={product?.name ?? ""} />
              </div>

              <div className="flex flex-col gap-2">
                <label>Current Stock (read-only)</label>
                <input className={readOnlyInputClass} type="text" disabled value={stock ?? "..."} />
              </div>

              <div className="flex flex-col gap-2">
                <label>Adjustment Type*</label>
                <div className="flex gap-3">
                  {adjustmentOptions.map((t) => (
                    <button
                      key={t.value}
                      type="button"
                      onClick={() => setType(t.value)}
                      className={`rounded-xl border px-5 py-3 ${
                        type === t.value ? "bg-on-surface-variant text-white" : ""
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <label htmlFor="quantity">Quantity*</label>
                <div className="flex gap-3">
                  <input
                    id="quantity"
                    className={`${inputClass} flex-1`}
                    inputMode="numeric"
                    placeholder="0"
                    value={quantityText}
                    onChange={(e) =>
                      setQuantityText(e.target.value.replace(/\D/g, "").replace(/^0+(?=\d)/, ""))
                    }
                  />
                  <button
                    type="button"
                    onClick={() => setQuantityText(String(quantity + 1))}
                    className="flex h-14 w-14 items-center justify-center rounded-xl border"
                  >
                    <Plus />
                  </button>
                  <button
                    type="button"
                    onClick={() => setQuantityText(String(Math.max(0, quantity - 1)))}
                    className="flex h-14 w-14 items-center justify-center rounded-xl border"
                  >
                    <Minus />
                  </button>
                </div>
                <span className="text-xs">
                  {resulting < 0
                    ? "Stock can't go below 0"
                    : type === "set"
                    ? "Enter the new stock quantity"
                    : "Enter a number higher than 0"}
                </span>
              </div>

              <div className="flex flex-col gap-2">
                <label htmlFor="note">Reason/Note*</label>
                <div className="relative">
                  <textarea
                    className={`${inputClass} min-h-32 resize-none`}
                    id="note"
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                    maxLength={MAX_DESC}
                    placeholder="Enter a description of the adjustment..."
                    />
                  <span className="absolute bottom-2 right-4 text-xs text-on-surface-variant">
                    {note.length}/{MAX_DESC}
                  </span>
                </div>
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
                <span className="wrap-break-word font-medium">{product?.name}</span>

                <span>Note</span>
                <span className="wrap-break-word font-medium">{note || "—"}</span>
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
      </Modal>
    </>
  );
}