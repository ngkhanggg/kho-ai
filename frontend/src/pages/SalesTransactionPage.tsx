import { useMemo, useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { ListChecks } from "lucide-react";
import { SearchBar } from "../components/ui/FilterBar";
import DataTableSection from "../components/ui/DataTableSection";
import ButtonWithIcon from "../components/ui/ButtonWithIcon";
import type { SalesRecordingRow } from "../types/sales";
import { transactionColumns } from "../components/sales/transactionColumns";
import type { TransactionLine } from "../components/sales/transactionColumns";
import { salesApi } from "../api/salesApi";
import BackArrow from "../components/ui/BackArrow";

const formatPrice = (n: number) => n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export default function SalesTransactionPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const initial = (location.state?.items ?? []) as SalesRecordingRow[];
  const [lines, setLines] = useState<TransactionLine[]>(() =>
    initial.map((r) => ({ ...r, quantity: 1 })),
  );
  const selectedIds = lines.map((l) => l.id);
  const [search, setSearch] = useState("");
  const [saving, setSaving] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const setQuantity = (id: string, quantity: number) =>
    setLines((prev) =>
      prev.map((l) => (l.id === id ? { ...l, quantity: Math.max(1, Math.floor(quantity) || 1) } : l)),
    );
  const remove = (id: string) => setLines((prev) => prev.filter((l) => l.id !== id));

  // Search only hides rows; the total and the sale still use ALL lines
  const visible = useMemo(() => {
    const q = search.trim().toLowerCase();
    return lines.filter(
      (l) => !q || l.productName.toLowerCase().includes(q) || l.sku.toLowerCase().includes(q),
    );
  }, [lines, search]);

  const total = lines.reduce((sum, l) => sum + l.unitPrice * l.quantity, 0);

  const columns = transactionColumns({ onQuantity: setQuantity, onRemove: remove });

  const recordSale = async () => {
    setSaving(true);
    if (saving || lines.length === 0) return;
    setSubmitError(null);
    try {
      await salesApi.create(
        lines.map((l) => ({ productId: l.productId, quantity: l.quantity, sellingPrice: l.unitPrice }))
      );
      navigate("/sales/history");
    } catch (e) {
      setSubmitError(e instanceof Error ? e.message : "Could not record the sale.");
    } finally {
      setSaving(false);
    }
  };

  // Opened directly (or refreshed) with nothing selected
  if (initial.length === 0) return <Navigate to="/sales/recording" replace />;

  return (
    <main className="flex flex-col gap-6">
        <h1 className="text-scrim-shadow text-3xl font-semibold">Sales</h1>
        <h1 className="text-scrim-shadow text-3xl font-semibold flex items-center gap-3">
            <Link to="/sales/recording" state={{ selectedIds }} aria-label="Back to products">
                <BackArrow />
            </Link>
            Add a transaction
            </h1>
      <div className="flex items-center justify-between">
        <SearchBar value={search} onChange={(v) => setSearch(v)} />
        <div className="flex items-center gap-4">
          <button type="button" className="underline" onClick={() => setSearch("")}>
            Clear Filters
          </button>
          <ButtonWithIcon
            icon={<ListChecks />}
            text={saving ? "Recording…" : "Record Sale"}
            buttonStyle={lines.length > 0 && !saving ? "button-primary" : "button-disabled"}
            disabled={lines.length === 0 || saving}
            onClick={recordSale}
          />
        </div>
      </div>

      {submitError && <p role="alert" className="text-error">{submitError}</p>}

      <DataTableSection
        columns={columns}
        data={visible}
        getRowKey={(l) => l.id}
        error={null}
        className="max-h-200"
        summary={["Total sale amount", "", "", "", formatPrice(total), ""]}
        empty={{
          title: "No items in this sale",
          description: "Go back and select some products.",
          action: <Link to="/sales/recording" className="button-primary">Back to products</Link>,
        }}
      />
    </main>
  );
}