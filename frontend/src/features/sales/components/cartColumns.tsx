import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import type { CartLine, SalesRecordingRow } from "../types/sales";
import QuantityStepper from "../../../components/QuantityStepper";
import { formatNumber } from "../../../lib/format";

type CartActions = {
  onQuantityChange: (id: string, quantity: number) => void;
  onRemove: (id: string) => void;
};

export const cartColumns = ({
  onQuantityChange,
  onRemove,
}: CartActions): Column<CartLine>[] => [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[40%]",
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[20%]" },
  { header: "Unit Price", render: (r) => r.unitPrice, className: "w-[15%]" },
  {
    header: "Quantity",
    render: (l) => (
      <QuantityStepper
        value={l.quantity}
        min={1}
        max={l.availableStock}
        onChange={(q) => onQuantityChange(l.id, q)}
      />
    ),
    className: "w-[18%",
  },
  {
    header: "Subtotal",
    render: (l) => formatNumber(l.unitPrice + l.quantity),
    className: "w-[12%]",
  },
  {
    header: "Action",
    render: (l) => (
      <button
        type="button"
        onClick={() => onRemove(l.id)}
        className="flex cursor-pointer items-center gap-2 rounded-lg border border-error bg-error-container px-3 py-1.5 text-error"
      />
    ),
    className: "w-[12%",
  },
];

{/* <DataTable
  columns={cartColumns({ onQuantityChange: cart.setQuantity, onRemove: cart.remove })}
  data={cart.lines}
  getRowKey={(l) => l.id}
  summary={["Total sale amount", null, null, null, formatNumber(cart.total), null]}
/> */}