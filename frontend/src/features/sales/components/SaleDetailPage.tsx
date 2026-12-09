import PageHeading from "../../../components/PageHeading";
import BackArrow from "../../../components/BackArrow";
import DataTable from "../../../components/DataTable";
import { saleItemColumns } from "./saleItemColumns";
import { useSaleDetail } from "../hooks/useSaleDetail";
import { useToast } from "../../../components/toast/useToast";
import { useParams, useNavigate, useLocation } from "react-router-dom";
import { useEffect } from "react";
import EmptyPage from "../../../components/EmptyPage";
import { TriangleAlert, PackageOpen } from "lucide-react";

export default function SaleDetailPage() {
    const saleId = useParams();

    if (!saleId || !/^\d+$/.test(String(saleId))) return <SaleNotFound />;

    const navigate = useNavigate();
    const location = useLocation();
    const { sale, loading, error } = useSaleDetail(Number(saleId));
    const toast = useToast();

    useEffect(() => {
        if (error) toast.error(error);
        else if (!loading && !sale) toast.warning("This sale is unavailable in the current shop");
    }, [error, loading, sale, toast]);

    const goBack = () => (navigate("/sales/history"));

    return (
        <div className="flex flex-col justify-end gap-10">
            <PageHeading title="Sales" />

            <header className="flex items-center gap-4">
                <BackArrow onClick={goBack} />
                <h2 className="text-2xl font-semibold text-scrim-shadow">View a transaction</h2>
            </header>

            {error ? (
            <EmptyPage
            icon={<TriangleAlert size={40} />}
            title="Couldn't load this transaction."
            description={error}
            />
            ) : loading ? (
            <DataTable
            columns={saleItemColumns()}
            getRowKey={(l) => l.id}
            summary={["Total sale amount", null, null, null, null, null]}
            skeletonRows={10}
            />
            ) : !sale ? (
            <NotFoundMessage />
            ) : (
            <>
                <dl className="grid grid-cols-[10rem_1fr] gap-y-3 rounded-xl bg-surface-container-low px-6 py-4">
                <dt className="text-on-surface-variant">Transaction ID</dt>
                <dd className="font-medium text-scrim-shadow">{sale?.id}</dd>

                <dt className="text-on-surface-variant">Date</dt>
                <dd className="font-medium text-scrim-shadow">{sale?.date}</dd>
            </dl>

            <DataTable
            columns={saleItemColumns()}
            data={sale.items}
            getRowKey={(l) => l.id}
            summary={["Total sale amount", null, null, null, sale?.total, null]}
            />
            </>
            )}
            
        </div>
    )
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
