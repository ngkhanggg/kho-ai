import { Funnel, Search } from "lucide-react";
import { fakeData } from "./fakeData";
import TablePagination, {
  usePagination,
} from "../../components/layout/product-management/TablePagination";
import ActiveChip from "../../components/layout/product-management/chips/ActiveChip";
import InActiveChip from "../../components/layout/product-management/chips/InActiveChip";

export default function ProductListingPage({ title }: { title: string }) {
  const { items, start, page, totalPages, goTo } = usePagination(fakeData, 10);

  return (
    <>
      <div className="px-4 py-4">
        {/* Header */}
        <div className="flex justify-between pb-8">
          <h1 className="text-3xl font-bold text-on-surface">{title}</h1>
          <button className="bg-primary rounded-lg text-white p-2 flex items-center">
            + Add product
          </button>
        </div>

        {/* Control */}
        <div className="flex justify-between items-center py-4">
          <div className="flex flex-1 gap-2 bg-secondary-container p-4 rounded-lg">
            <Search /> Search by product name or SKU
          </div>

          <div className="flex flex-1 gap-8 justify-end">
            <div className="flex gap-2 bg-secondary-container p-4 rounded-lg">
              <Funnel /> Category: Category 1
            </div>
            <div className="flex gap-2 bg-secondary-container p-4 rounded-lg">
              <Funnel /> Status: Active
            </div>
          </div>
        </div>

        {/* Table */}
        <table className="w-full table-fixed border border-separate border-spacing-0 rounded-xl overflow-hidden border-outline">
          <thead>
            <tr className="bg-surface-container-highest text-left">
              <th className="p-4 w-[39%] text-on-surface-variant font-normal">
                Product
              </th>
              <th className="p-4 w-[14%] text-on-surface-variant font-normal">
                SKU
              </th>
              <th className="p-4 w-[14%] text-on-surface-variant font-normal">
                Category
              </th>
              <th className="p-4 w-[14%] text-on-surface-variant font-normal">
                Unit Price
              </th>
              <th className="p-4 w-[14%] text-on-surface-variant font-normal">
                Status
              </th>
              <th className="p-4 w-[5%]"></th>
            </tr>
          </thead>

          <tbody>
            {items.map((product, i) => (
              <tr
                key={product.sku}
                className={
                  i % 2 === 0 ? "bg-surface" : "bg-surface-container-low"
                }
              >
                <td className="p-2">
                  <div className="flex items-center gap-2">
                    <img
                      src={product.img}
                      alt=""
                      className="w-8 h-8 rounded-lg"
                    />
                    {start + i + 1}. {product.name}
                  </div>
                </td>
                <td className="p-2">{product.sku}</td>
                <td className="p-2">{product.cat}</td>
                <td className="p-2">{product.price}</td>
                <td className="p-2">
                  {product.status.trim().toLowerCase() === "active" ? (
                    <ActiveChip />
                  ) : (
                    <InActiveChip />
                  )}
                </td>
                <td className="p-2">...</td>
              </tr>
            ))}
          </tbody>
        </table>

        {/* Pagination */}
        <TablePagination page={page} totalPages={totalPages} onChange={goTo} />
      </div>
    </>
  );
}
