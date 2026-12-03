import { X } from "lucide-react";
import type { Product } from "../../features/product-management/types";
import ActiveChip from "../product-management/chips/ActiveChip";
import InActiveChip from "../product-management/chips/InActiveChip";

type SideModalProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
};

export default function InventorySideModal({
  product,
  open,
  onClose,
}: SideModalProps) {
  return (
    <>
      {/* Dimmed cover */}
      <div
        onClick={onClose}
        className={`fixed inset-0 z-40 bg-black/50 transition-opacity duration-300 ${
          open ? "opacity-100" : "opacity-0 pointer-events-none"
        }`}
      />

      {/* Panel */}
      <aside
        className={`min-w-1/3 fixed right-0 top-0 z-50 h-screen w-96 overflow-y-auto bg-surface p-6 shadow-xl transition-transform duration-300 ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
      >
        {product && (
          <>
            <div className="flex justify-between">
              <h1 className="text-xl font-semibold">Inventory Detail</h1>
              <button onClick={onClose} className="mb-4 cursor-pointer">
                <X />
              </button>
            </div>

            <img
              src={product.img}
              alt={product.name}
              className="w-full rounded-3xl my-4 max-h-2/4"
            />

            <div className="grid grid-cols-3 gap-4">
              <div>Product Name</div>
              <div className="col-span-2">{product.name}</div>

              <div>SKU</div>
              <div className="col-span-2">{product.sku}</div>

              <div>Current Stock Quantity</div>
              <div className="col-span-2">67</div>
              {/* <div className="col-span-2">{product.quantity}</div> */}

              <div>Inventory History</div>
              {/* <div>{product.description}</div> */}
              <button className="col-span-2 bg-secondary-container text-on-secondary-container border-1 rounded-xl">
                See History
              </button>
            </div>
          </>
        )}
      </aside>
    </>
  );
}
