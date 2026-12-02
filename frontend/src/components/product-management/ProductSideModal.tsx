import { X } from "lucide-react";
import type { Product } from "../../features/product-management/types";
import ActiveChip from "./chips/ActiveChip";
import InActiveChip from "./chips/InActiveChip";

type SideModalProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
};

export default function ProductSideModal({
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
              <h1 className="text-xl font-semibold">{product.name}</h1>
              <button onClick={onClose} className="mb-4 cursor-pointer">
                <X />
              </button>
            </div>

            <div className="flex gap-2 text-sm text-on-surface-variant my-2 justify-between">
              <span>{product.sku}</span>
              <span>Created 6 July 2026</span> <span>Updated Last Night</span>
            </div>

            <img
              src={product.img}
              alt={product.name}
              className="w-full rounded-3xl my-4 max-h-2/4"
            />

            <div className="grid grid-cols-3 gap-4">
              <div>Price</div>
              <div className="col-span-2">{product.price} VND</div>

              <div>Category</div>
              <div className="col-span-2">{product.cat}</div>

              <div>Status</div>
              <div className="col-span-2">
                {product.status === "active" ? (
                  <ActiveChip />
                ) : (
                  <InActiveChip />
                )}
              </div>

              <div>Description</div>
              {/* <div>{product.description}</div> */}
              <div className="col-span-2">
                Lorem ipsum, dolor sit amet consectetur adipisicing elit. At
                adipisci nobis aliquam nesciunt dolore ipsa molestias quo
                similique dicta accusamus suscipit, id assumenda optio
                reprehenderit maxime fugiat magni, soluta sunt.
              </div>
            </div>
          </>
        )}
      </aside>
    </>
  );
}
