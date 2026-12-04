import { useState } from "react";
import { ChevronDown } from "lucide-react";
import DimmedCover from "../../DimmedCover";
import { Product } from "../../../features/product-management/types";

type EditProductFormProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
};

const MAX_DESC = 255;
const inputClass =
  "bg-surface-container-highest text-on-surface rounded-xl p-4 w-full";

export default function EditProductForm({ product, open, onClose }: EditProductFormProps) {
  const [description, setDescription] = useState("");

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
        <form className="flex flex-col gap-4">
          <h1 className="font-bold text-2xl">Edit Product</h1>

          <div className="flex flex-col gap-2">
            <label htmlFor="pName">Product Name*</label>
            <input id="pName" className={inputClass} type="text" defaultValue={product?.name} />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pSku">SKU (read-only)</label>
            <input disabled id="pSku" className={inputClass} type="text" defaultValue={product?.sku} />
          </div>

          <div className="flex flex-col gap-2">
            <label htmlFor="pPrice">Unit Price*</label>
            <input id="pPrice" className={inputClass} type="text" defaultValue={product?.price} />
          </div>

          {/* Category with dropdown icon */}
          <div className="flex flex-col gap-2">
            <label htmlFor="pCategory">Category*</label>
            <div className="relative">
              <select
                id="pCategory"
                className={`${inputClass} appearance-none pr-12`}
                defaultValue=""
              >
                <option value="" disabled>Select a category</option>
                <option>Sleek Accessory Kit</option>
              </select>
              <ChevronDown className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2" />
            </div>
          </div>

          {/* Description with counter */}
          <div className="flex flex-col gap-2">
            <label htmlFor="pDescription">Description (Optional)</label>
            <div className="relative">
              <textarea
                id="pDescription"
                className={`${inputClass} min-h-30 pb-8 resize-none`}
                maxLength={MAX_DESC}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
              <span className="absolute bottom-2 right-4 text-xs text-on-surface-variant">
                {description.length}/{MAX_DESC}
              </span>
            </div>
          </div>

          {/* Buttons, bottom right */}
          <div className="flex justify-end gap-2">
            <button className="p-4 border-1 rounded-xl" type="button" onClick={onClose}>Cancel</button>
            <button className="p-4 px-8 border-1 bg-primary text-white rounded-xl" type="submit">Save</button>
          </div>
        </form>
      </div>
    </>
  );
}