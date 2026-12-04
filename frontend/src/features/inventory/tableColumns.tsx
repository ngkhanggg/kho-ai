import { ReactNode } from "react";
import {
  InventoryListingRow,
  StockStatus,
} from "./mockData";
import { InventoryHistoryRow } from "./api/inventoryHistoryApi";
import { Diff } from "lucide-react";

export type Column<T> = {
  header: string;
  render: (row: T) => ReactNode;
  className?: string
};

const formatDate = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

function ProductCell({ name, imageUrl }: { name: string; imageUrl: string }) {
  return (
    <div className="flex items-center gap-8 min-[52px]">
      <img src={imageUrl} alt="" className="h-7 w-7 rounded-sm object-cover" />
      <span className="truncate">{name}</span>
    </div>
  );
}

// Might reuse the same chips components
function StatusBadge({ status }: { status: StockStatus }) {
  const styles =
    status === "Normal"
      ? "bg-safe-container border-on-safe-container text-on-safe-container"
      : "bg-error-container border-on-error-container text-on-error-container";
  return (
    <span
      className={`rounded-full border px-3 py-8 justify-center items-center gap-2 ${styles}`}
    >
      {status}
    </span>
  );
}

export const historyColumns: Column<InventoryHistoryRow>[] = [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
    className: "w-[26%]"
  },
  { header: "SKU", render: (r) => r.sku, className: "w-[14%]" },
  { header: "Type", render: (r) => r.type, className: "w-[14%]" },
  { header: "Previous", render: (r) => r.previous, className: "w-[10%]" },
  { header: "Changed", render: (r) => r.changed, className: "w-[10%]" },
  { header: "Current", render: (r) => r.current, className: "w-[10%]" },
  { header: "Date & Time", render: (r) => formatDate(r.dateTime), className: "w-[16%]" },
];

export const listingColumns: Column<InventoryListingRow>[] = [
  {
    header: "Product",
    render: (r) => <ProductCell name={r.productName} imageUrl={r.imageUrl} />,
  },
  { header: "SKU", render: (r) => r.sku },
  { header: "Category", render: (r) => r.category },
  { header: "Stock Quantity", render: (r) => r.stockQuantity },
  {
    header: "Stock Status",
    render: (r) => <StatusBadge status={r.stockStatus} />,
  },
  {
    header: "",
    render: () => (
      <button className="bg-secondary-container text-on-secondary-container rounded border p-1 gap-1 text-xs">
        <Diff className="text-on-secondary-container" size={24} />
        Adjust
      </button>
    ),
  },
];
