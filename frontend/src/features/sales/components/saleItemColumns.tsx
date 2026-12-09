import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import { SaleItemRow } from "../types/historyTypes";

export const saleItemColumns = (): Column<SaleItemRow>[] => [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[40%]",
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[20%]" },
  { header: "Unit Price", render: (r) => r.unitPrice, className: "w-[15%]" },
  {
    header: "Quantity", render: (r) => r.quantity, className: "w-[18%]" },
  {
    header: "Subtotal",
    render: (r) => r.subtotal,
    className: "w-[12%]",
  },
];