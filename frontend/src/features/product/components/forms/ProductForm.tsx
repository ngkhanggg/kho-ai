import { useState } from "react";
import { ChevronDown } from "lucide-react";
import Modal from "../../../../components/modals/Modal";
import { errorMessage } from "../../../../lib/apiErrors";
import { productsApi } from "../../api/productsApi";
import type { Product } from "../../types/types";

type ProductFormProps = {
  mode: "add" | "edit";
  product?: Product | null; // the product being edited
  open: boolean;
  onClose: () => void;
  onSaved?: () => void;
};

const MAX_DESC = 255;
const inputClass = "bg-surface-container-highest text-on-surface rounded-xl p-4 w-full";
// TODO: load the real categories from the backend
const CATEGORIES = ["Sleek Accessory Kit"];

// One form for both creating and editing a product.
// Give it `key={product?.id}` when editing so it starts fresh for each product.
export default function ProductForm({ mode, product, open, onClose, onSaved }: ProductFormProps) {
  const editing = mode === "edit";
  const [description, setDescription] = useState(product?.description ?? "");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const categories = [...new Set([product?.cat, ...CATEGORIES].filter(Boolean))] as string[];

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const f = new FormData(form);
    const fields = {
      product_name: f.get("product_name") as string,
      unit_price: Number(f.get("unit_price")),
      product_category: f.get("product_category") as string,
      description: (f.get("description") as string) || null,
    };

    setSaving(true);
    try {
      if (editing) {
        if (!product) return;
        await productsApi.update(product.id, fields);
      } else {
        await productsApi.create({ ...fields, sku: f.get("sku") as string });
        form.reset();
        setDescription("");
      }
      setError("");
      onSaved?.();
    } catch (err) {
      setError(errorMessage(err)); // e.g. duplicate SKU (409)
    } finally {
      setSaving(false);
    }
  }

  return (
    <Modal open={open} onClose={onClose}>
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <h1 className="font-bold text-2xl">{editing ? "Edit Product" : "Add Product"}</h1>

        <div className="flex flex-col gap-2">
          <label htmlFor="pName">Product Name*</label>
          <input id="pName" name="product_name" required className={inputClass} type="text"
            placeholder="Innovative Gadget Pro" defaultValue={product?.name} />
        </div>

        <div className="flex flex-col gap-2">
          <label htmlFor="pSku">{editing ? "SKU (read-only)" : "SKU*"}</label>
          <input id="pSku" name="sku" required={!editing} disabled={editing} className={inputClass}
            type="text" placeholder="SKU-001" defaultValue={product?.sku} />
        </div>

        <div className="flex flex-col gap-2">
          <label htmlFor="pPrice">Unit Price*</label>
          <input id="pPrice" name="unit_price" required className={inputClass} type="number"
            min="0" step="0.01" placeholder="67000" defaultValue={product?.price} />
        </div>

        <div className="flex flex-col gap-2">
          <label htmlFor="pCategory">Category*</label>
          <div className="relative">
            <select id="pCategory" name="product_category" required
              className={`${inputClass} appearance-none pr-12`} defaultValue={product?.cat ?? ""}>
              <option value="" disabled>Select a category</option>
              {categories.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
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
    </Modal>
  );
}
