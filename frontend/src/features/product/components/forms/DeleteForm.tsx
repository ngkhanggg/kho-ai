import { Archive } from "lucide-react";
import { Product } from "../../types/types"
import DimmedCover from "../../../../components/DimmedCover";

type DeleteFormProps = {
    product: Product | null;
    open: boolean
    onClose: () => void;
    onConfirm: () => void;
}

export default function DeleteForm({product, open, onClose, onConfirm}: DeleteFormProps) {
    return(
        <>
            <DimmedCover open={open} onClick={onClose} />

            <div
                className={`fixed left-1/2 top-1/2 z-50 min-w-1/3 w-full max-w-md max-h-[90vh] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl bg-surface-container-low p-6 shadow-xl transition duration-300 flex flex-col items-center gap-4 ${
                open
                    ? "opacity-100 scale-100"
                    : "opacity-0 scale-95 pointer-events-none"
                }`}
            >
                <div className=""><Archive size={40}/></div>
                <h1 className="text-xl">Deactivate <span className="text-primary">{product?.name}</span>?</h1>
                <div>Deactivating this product will turn the product status into <b>inactive.</b></div>
                <div className="flex gap-4">
                    <button type="button" onClick={onClose} className="border-1 p-4 rounded-xl">
                        Cancel
                    </button>
                    <button type="button" onClick={onConfirm} className="bg-error text-white p-4 rounded-xl">
                        Confirm
                    </button>
                </div>
            </div>
        </>
    )
}