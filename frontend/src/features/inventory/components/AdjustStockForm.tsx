import DimmedCover from "../../../components/DimmedCover";
import { Product } from "../../product/types/types";


type AdjustStockFormProps = {
    product: Product | null;
    open: boolean
    onClose: () => void;   
}

export default function AdjustStockForm({product, open, onClose}: AdjustStockFormProps) {
    return(
        <>
            <DimmedCover open={open} onClick={onClose} />

            <div
                className={`fixed left-1/2 top-1/2 z-50 min-w-1/3 w-full max-w-md max-h-[90vh] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl bg-surface-container-low p-6 shadow-xl transition duration-300 flex flex-col gap-4 ${
                open
                    ? "opacity-100 scale-100"
                    : "opacity-0 scale-95 pointer-events-none"
                }`}
            >
                {/* Header */}
                <h1>Adjust Stock</h1>
                <div className="flex">
                    <div><span>1</span>Adjust Stock</div>
                    <div></div>
                    <div><span>2</span>Confirm Adjustment</div>
                </div>
                <div className="flex">
                    {/* Left */}
                    <div className="flex-col flex-3">
                        <form action="">
                            <div className="flex flex-col">
                                <label htmlFor="">Product Name (read-only)</label>
                                <input type="text" disabled value={product?.name}/>
                            </div>
                            <div className="flex flex-col">
                                <label htmlFor="">Current Stock (read-only)</label>
                                {/* Missing  */}
                                {/* <input type="text" disabled value={product?.stock}/>  */}
                                <input type="text" disabled value={"67"}/> 
                            </div>

                            <label htmlFor="">Adjustment Type*</label>
                            <div className="flex gap-2">
                                <button>Stock In</button>
                                <button>Stock Out</button>
                                <button>Stock Correction</button>
                            </div>
                            <label htmlFor="">Quantity*</label>
                            <div className="flex gap-1">
                                <input type="text" value={"67"}/>
                                <div className="flex">
                                    <button>+</button>
                                    <button>-</button>
                                </div>
                            </div>
                            <label htmlFor="">Reason/Note</label>
                            <textarea
                                id="pDescription"
                                value={product?.description}
                            />
                            <div className="flex justify-end gap-2">
                                <button className="p-4 border-1 rounded-xl" type="button" onClick={onClose}>Cancel</button>
                                <button className="p-4 px-8 border-1 bg-primary text-white rounded-xl" type="submit">Save</button>
                            </div>
                        </form>
                    </div>
                    {/* Right */}
                    <div className="flex-col flex-1">
                        <span>Quantity Summary</span>
                        <div className="flex justify-between">
                            <span>Current Stock</span>
                            <span>67</span>
                        </div>

                        <div className="flex justify-between">
                            <span>Adjustment (Stock In)</span>
                            <span>+ 100</span>
                        </div>

                        <div className="flex justify-between">
                            <span>Resulting Stock</span>
                            <span>167</span>
                        </div>
                    </div>
                </div>
            </div>
        </>
    )
}