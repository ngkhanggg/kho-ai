import type { Column } from "@/components/ui/DataTable";
import Skeleton from "@/components/ui/Skeleton";
import ProductCell from "@/components/product/ProductCell";
import NumberCell from "@/components/recommendation/NumberCell";
import SuggestedQuantityCell from "@/components/recommendation/SuggestedQuantityCell";
import type { Recommendation } from "@/types/recommendation";

const numberSkeleton = <Skeleton className="ml-auto h-4 w-10" />;

export const recommendationColumns: Column<Recommendation>[] = [
  {
    header: "Product",
    // TODO: synchronize and fix image url in every modules
    render: (r) => <ProductCell name={r.name} imageUrl={`/api/v1/products/${r.id}/image`} />,
    className: "w-[23%]",
    skeleton: (
      <div className="flex items-center gap-3">
        <Skeleton className="h-8 w-8 shrink-0" />
        <Skeleton className="h-4 w-2/3" />
      </div>
    ),
  },
  {
    header: "SKU",
    render: (r) => r.sku,
    className: "w-[11%]",
    skeleton: <Skeleton className="h-4 w-2/3" />,
  },
  {
    header: "Current Stock",
    render: (r) => <NumberCell value={r.stock} missingLabel="Not recorded" />,
    className: "w-[14%] text-right",
    skeleton: numberSkeleton,
  },
  {
    header: "Forecast Demand",
    render: (r) => <NumberCell value={r.demand} missingLabel="No forecast" />,
    className: "w-[17%] text-right",
    skeleton: numberSkeleton,
  },
  {
    header: "Safety Stock",
    render: (r) => <NumberCell value={r.safetyStock} missingLabel="Not recorded" />,
    className: "w-[13%] text-right",
    skeleton: numberSkeleton,
  },
  {
    header: "Suggested Quantity",
    render: (r) => <SuggestedQuantityCell item={r} />,
    className: "w-[22%]",
    skeleton: <Skeleton className="h-4 w-3/4" />,
  },
];
