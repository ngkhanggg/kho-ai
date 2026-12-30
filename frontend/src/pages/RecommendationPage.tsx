import { useMemo } from "react";
import { CircleAlert, Plus } from "lucide-react";
import { Link } from "react-router-dom";
import { recommendationsApi } from "@/api/recommendationsApi";
import SideModal from "@/components/modals/SideModal";
import Pagination from "@/components/pagination/Pagination";
import RecommendationDetail from "@/components/recommendation/RecommendationDetail";
import { recommendationColumns } from "@/components/recommendation/recommendationColumns";
import ButtonWithoutIcon from "@/components/ui/ButtonWithoutIcon";
import DataTableSection from "@/components/ui/DataTableSection";
import InfoTooltip from "@/components/ui/InfoTooltip";
import PageHeading from "@/components/ui/PageHeading";
import Skeleton from "@/components/ui/Skeleton";
import { useFetch } from "@/hooks/useFetch";
import { useModalTarget } from "@/hooks/useModalTarget";
import { usePagination } from "@/hooks/usePagination";
import { formatPeriod } from "@/lib/format";
import { sortRecommendations } from "@/services/recommendation";
import type { Recommendation } from "@/types/recommendation";

const ruleTooltip = (
  <InfoTooltip label="How suggestions work">
    <p>Suggested quantity = forecast demand + safety stock − current stock, never below 0.</p>
    <p>Limited data means the sales history is short, so the forecast may be less accurate.</p>
  </InfoTooltip>
);

export default function RecommendationPage() {
  const { data, loading, error, reload } = useFetch(recommendationsApi.list);
  // Sort the whole list before slicing it into pages
  const sorted = useMemo(() => sortRecommendations(data?.items ?? []), [data]);
  const { items, page, totalPages, goTo } = usePagination(sorted);
  const detail = useModalTarget<Recommendation>();

  // The rule and the period only make sense next to a table (loading or loaded)
  const showsTable = !error && (loading || items.length > 0);

  return (
    <main className="flex flex-col gap-6">
      <PageHeading
        title="Recommendations"
        info={showsTable && ruleTooltip}
        subtitle={
          showsTable &&
          (data ? <p className="text-lg font-bold text-on-surface-variant">Forecast for {formatPeriod(data.period)}</p> : <Skeleton className="h-7 w-60" />)
        }
      />

      <DataTableSection
        columns={recommendationColumns}
        data={items}
        getRowKey={(r) => r.id}
        onRowClick={detail.show}
        rowClassName="h-16"
        loading={loading}
        error={error}
        errorState={{
          icon: <CircleAlert size={40} className="text-error" />,
          title: "Couldn't load recommendations",
          description: "Check your connection, then try again.",
          action: <ButtonWithoutIcon text="Try Again" buttonStyle="button-primary" onClick={reload} />,
        }}
        empty={{
          title: "No products yet.",
          description: "Add your first product to start getting restock suggestions.",
          action: (
            <Link to="/products" className="button-primary">
              <Plus /> Add Product
            </Link>
          ),
        }}
        footer={<Pagination page={page} totalPages={totalPages} onPageChange={goTo} />}
      />

      <SideModal open={detail.open} onClose={detail.close} title={detail.target?.name ?? ""}>
        {detail.target && data && <RecommendationDetail item={detail.target} period={data.period} />}
      </SideModal>
    </main>
  );
}
