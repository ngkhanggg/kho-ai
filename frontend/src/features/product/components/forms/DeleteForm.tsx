import { Archive } from "lucide-react";
import Modal from "../../../../components/modals/Modal";
import type { Product } from "../../types/types";

type DeleteFormProps = {
  product: Product | null;
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
};

export default function DeleteForm({ product, open, onClose, onConfirm }: DeleteFormProps) {
  return (
    <Modal open={open} onClose={onClose} className="flex flex-col items-center gap-4">
      <Archive size={40} />
      <h1 className="text-xl">
        Deactivate <span className="text-primary">{product?.name}</span>?
      </h1>
      <div>
        Deactivating this product will turn the product status into <b>inactive.</b>
      </div>
      <div className="flex gap-4">
        <button type="button" onClick={onClose} className="border-1 p-4 rounded-xl">
          Cancel
        </button>
        <button type="button" onClick={onConfirm} className="bg-error text-white p-4 rounded-xl">
          Confirm
        </button>
      </div>
    </Modal>
  );
}
