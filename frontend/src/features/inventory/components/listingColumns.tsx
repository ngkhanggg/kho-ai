import { Diff } from "lucide-react";
import type { Column } from "../../../components/DataTable";
import StatusChip from "../../../components/StatusChip";
import {
  categoryCol,
  productCol,
  skuCol,
} from "../../product/components/productColumns";
import { stockStatus } from "../services/stock";
import type { StockedProduct } from "../types/listingTypes";

// Product / SKU / Category come from the product table
export const listingColumns = (onAdjust: (p: StockedProduct) => void): Column<StockedProduct>[] => [
  productCol,
  skuCol,
  categoryCol,
  { header: "Stock Quantity", render: (p) => p.stock, className: "w-fit" },
  {
    header: "Stock Status",
    render: (p) => {
      const status = stockStatus(p.stock);
      return <StatusChip tone={status === "Normal" ? "safe" : "error"}>{status}</StatusChip>;
    },
    className: "w-fit",
  },
  {
    header: "",
    render: (p) => (
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation(); // adjusting must not also open the detail panel
          onAdjust(p);
        }}
        className="flex cursor-pointer items-center gap-1 rounded-xl border-1 bg-secondary-container p-1 text-on-secondary-container"
      >
        <Diff /> Adjust
      </button>
    ),
    className: "w-fit",
  },
];
