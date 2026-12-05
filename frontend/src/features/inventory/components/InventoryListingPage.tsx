
import { useState } from "react";
import ProductTable from "../../product/components/ProductTable";
import TableControl from "../../product/components/TableControl";

import { fakeProducts } from "../../product/services/fakeProducts";
import { Product } from "../../product/types/types";
import AdjustStockForm from "./AdjustStockForm";


export default function InventoryListingPage() {
    const [adjusting, setAdjusting] = useState<Product | null>(null);
    const [adjustOpen, setAdjustOpen] = useState(false);
  
    return (
        <>
            <div>
                {/* Control */}
                <TableControl />

                {/* Table */}
                <ProductTable
                    products={fakeProducts}
                    onAdjust={(product) => {
                        setAdjusting(product);
                        setAdjustOpen(true);
                    }}
                />

                <AdjustStockForm
                    key={adjusting?.sku}
                    product={adjusting}
                    open={adjustOpen}
                    onClose={() => setAdjustOpen(false)}
                />
            </div>
        </> 
    );
}
