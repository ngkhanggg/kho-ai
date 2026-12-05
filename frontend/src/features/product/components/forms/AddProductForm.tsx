import { useState } from "react";
import { ChevronDown } from "lucide-react";
import DimmedCover from "../../../../components/DimmedCover";
import { productsApi } from "../../products";

type AddProductFormProps = {
  open: boolean;
  onClose: () => void;
  onSaved?: () => void;
};

const MAX_DESC = 255;
const inputClass =
  "bg-surface-container-highest text-on-surface rounded-xl p-4 w-full";

export default function AddProductForm({ open, onClose, onSaved }: AddProductFormProps) {
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const f = new FormData(form);

    setSaving(true);
    try {
      await productsApi.create({
        product_name: f.get("product_name") as string,
        sku: f.get("sku") as string,
        unit_price: Number(f.get("unit_price")),
        product_category: f.get("product_category") as string,
        description: (f.get("description") as string) || null,
      });
      form.reset();
      setDescription("");
      setError("");
      onSaved?.();
    } catch (err) {
      setError((err as Error).message); // e.g. duplicate SKU (409)
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <DimmedCover open={open} onClick={onClose} />

      <div
        className={`fixed left-1/2 top-1/2 z-50 min-w-1/3 w-full max-w-md max-h-[90vh] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl bg-surface-container-low p-6 shadow-xl transition duration-300 ${
          open
            ? "opacity-100 scale-100"
            : "opacity-0 scale-95 pointer-events-none"
        }`}
      >
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <h1 className="font-bold text-2xl">Add Product</h1>

          <div className="flex flex-col gap-2">
            <label htmlFor="pName">Product Name*</label>
            <input id="pName" name="product_name" required className={inputClass}
              type="text" placeholder="Innovative Gadget Pro" />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pSku">SKU*</label>
            <input id="pSku" name="sku" required className={inputClass}
              type="text" placeholder="SKU-001" />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pPrice">Unit Price*</label>
            <input id="pPrice" name="unit_price" required className={inputClass}
              type="number" min="0" step="0.01" placeholder="67000" />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pCategory">Category*</label>
            <div className="relative">
              <select id="pCategory" name="product_category" required
                className={`${inputClass} appearance-none pr-12`} defaultValue="">
                <option value="" disabled>Select a category</option>
                <option value="Sleek Accessory Kit">Sleek Accessory Kit</option>
              </select>
              <ChevronDown className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2" />
            </div>
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pDescription">Description (Optional)</label>
            <div className="relative">
              <textarea id="pDescription" name="description"
                className={`${inputClass} min-h-30 pb-8 resize-none`}
                maxLength={MAX_DESC}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Demo description" />
              <span className="absolute bottom-2 right-4 text-xs text-on-surface-variant">
                {description.length}/{MAX_DESC}
              </span>
            </div>
          </div>

          {error && <p className="text-red-600">{error}</p>}

          <div className="flex justify-end gap-2">
            <button className="p-4 border-1 rounded-xl" type="button" onClick={onClose}>Cancel</button>
            <button disabled={saving} className="p-4 px-8 border-1 bg-primary text-white rounded-xl" type="submit">
              {saving ? "Saving..." : "Save"}
            </button>
          </div>
        </form>
      </div>
    </>
  );
}