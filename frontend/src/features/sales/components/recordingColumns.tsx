import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import { SalesRecordingRow } from "../types/sales";
import type { Selection } from "../hooks/useSelection";

export const recordingColumns = (sel: Selection): Column<SalesRecordingRow>[] => [
  {
    header: (
      <input
        type="checkbox"
        aria-label="Select all product"
        checked={sel.allSelected}
        ref={(el) => {
          if (el) el.indeterminate = sel.someSelected && !sel.allSelected;
        }}
        onChange={sel.toggleAll}
      />
    ),
    render: (r) => (
      <input
        type="checkbox"
        aria-label={`Select ${r.productName}`}
        checked={sel.isSelected(r.id)}
        onChange={() => sel.toggle(r.id)}
      />
    ),
    className: "w-[5%]",
  },
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[40%]",
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[25%]" },
  { header: "Unit Price", render: (r) => r.unitPrice, className: "w-[15%]" },
  {
    header: "Available Stock",
    render: (r) => r.availableStock,
    className: "w-[15%]",
  },
];
