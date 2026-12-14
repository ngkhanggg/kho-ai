import { Minus, Plus, Trash2 } from "lucide-react";
import type { Column } from "../../../components/DataTable";
import ProductCell from "../../../components/ProductCell";
import type { SalesRecordingRow } from "../types/sales";

export type TransactionLine = SalesRecordingRow & { quantity: number };

const formatPrice = (n: number) => n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

type Handlers = {
  onQuantity: (id: string, quantity: number) => void;
  onRemove: (id: string) => void;
};

export const transactionColumns = ({ onQuantity, onRemove }: Handlers): Column<TransactionLine>[] => [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[30%]",
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[16%]" },
  { header: "Unit Price", render: (r) => formatPrice(r.unitPrice), className: "w-[14%]" },
  {
    header: "Quantity",
    className: "w-[16%]",
    render: (r) => (
      <div className="inline-flex items-center rounded-md border border-outline">
        <button
          type="button"
          aria-label={`Decrease quantity of ${r.productName}`}
          className="px-3 py-2 disabled:opacity-40"
          disabled={r.quantity <= 1}
          onClick={() => onQuantity(r.id, r.quantity - 1)}
        >
          <Minus size={14} />
        </button>
        <input
          type="number"
          min={1}
          aria-label={`Quantity of ${r.productName}`}
          value={r.quantity}
          onChange={(e) => onQuantity(r.id, Number(e.target.value))}
          className="w-12 bg-transparent text-center"
        />
        <button
          type="button"
          aria-label={`Increase quantity of ${r.productName}`}
          className="px-3 py-2"
          onClick={() => onQuantity(r.id, r.quantity + 1)}
        >
          <Plus size={14} />
        </button>
      </div>
    ),
  },
  { header: "Subtotal", render: (r) => formatPrice(r.unitPrice * r.quantity), className: "w-[12%]" },
  {
    header: "Action",
    className: "w-[12%]",
    render: (r) => (
      <button
        type="button"
        onClick={() => onRemove(r.id)}
        className="inline-flex items-center gap-2 rounded-md border border-error px-3 py-2 text-error"
      >
        <Trash2 size={16} /> Remove
      </button>
    ),
  },
];