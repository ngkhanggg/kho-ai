import { PackageOpen, TriangleAlert } from "lucide-react";
import { useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import BackArrow from "../../../components/BackArrow";
import DataTable from "../../../components/DataTable";
import EmptyPage from "../../../components/EmptyPage";
import PageHeading from "../../../components/PageHeading";
import { useToast } from "../../../components/toast/useToast";
import { formatNumber, formatOrdinalDateTime } from "../../../lib/format";
import { useSaleDetail } from "../hooks/useSaleDetail";
import { saleItemColumns } from "./saleItemColumns";

// Outer component: only reads and checks the :saleId from the URL.
export default function SaleDetailPage() {
  const { saleId } = useParams(); // useParams() returns an OBJECT: take the field out of it

  if (!saleId || !/^\d+$/.test(saleId)) return <SaleNotFound />;

  return <SaleDetailContent key={saleId} saleId={Number(saleId)} />;
}

function SaleDetailContent({ saleId }: { saleId: number }) {
  const navigate = useNavigate();
  const toast = useToast();
  const { sale, loading, error } = useSaleDetail(saleId);

  // A toast is a side effect, so it goes in an effect, not in the render
  useEffect(() => {
    if (error) toast.error("Couldn't load this transaction", error);
    else if (!loading && !sale)
      toast.warning("Transaction not found", "This sale is unavailable in the current shop");
  }, [error, loading, sale, toast]);

  return (
    <div className="flex flex-col justify-end gap-10">
      <PageHeading title="Sales" />

      <header className="flex items-center gap-4">
        <BackArrow onClick={() => navigate("/sales/history")} />
        <h2 className="text-2xl font-semibold text-scrim-shadow">View a transaction</h2>
      </header>

      {error ? (
        <EmptyPage
          icon={<TriangleAlert size={40} />}
          title="Couldn't load this transaction"
          description={error}
        />
      ) : loading ? (
        <DataTable
          columns={saleItemColumns()}
          getRowKey={(l) => l.id}
          loading
          skeletonRows={5}
        />
      ) : !sale ? (
        <NotFoundMessage />
      ) : (
        <>
          <dl className="grid grid-cols-[10rem_1fr] gap-y-3 rounded-xl bg-surface-container-low px-6 py-4">
            <dt className="text-on-surface-variant">Transaction ID</dt>
            <dd className="font-medium text-scrim-shadow">{sale.id}</dd>

            <dt className="text-on-surface-variant">Date</dt>
            <dd className="font-medium text-scrim-shadow">{formatOrdinalDateTime(sale.date)}</dd>
          </dl>

          <DataTable
            columns={saleItemColumns()}
            data={sale.items}
            getRowKey={(l) => l.id}
            summary={["Total sale amount", null, null, , null, formatNumber(sale.total)]}
            className="max-h-[calc(12*3rem+2px)]"
          />
        </>
      )}
    </div>
  );
}

const NotFoundMessage = () => (
  <EmptyPage
    icon={<PackageOpen size={40} />}
    title="Transaction not found"
    description="This sale is unavailable in the current shop."
  />
);

// Same message, for a malformed id in the URL (/sales/history/abc)
function SaleNotFound() {
  const navigate = useNavigate();
  return (
    <div className="flex flex-col justify-end gap-10">
      <PageHeading title="Sales" />
      <header className="flex items-center gap-4">
        <BackArrow onClick={() => navigate("/sales/history")} />
        <h2 className="text-2xl font-semibold text-scrim-shadow">View a transaction</h2>
      </header>
      <NotFoundMessage />
    </div>
  );
}