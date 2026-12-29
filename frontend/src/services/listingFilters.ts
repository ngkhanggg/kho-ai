import type { Option } from "@/components/ui/FilterBar";
import type { ListingFilters, StockedProduct, StockStatus } from "@/types/inventory";
import { stockStatus } from "@/services/stock";

export const emptyListingFilters: ListingFilters = {
  search: "",
  category: "",
  stockStatus: "",
};

export const STOCK_STATUS_OPTIONS: Option<StockStatus>[] = [
  { value: "Normal", label: "Normal" },
  { value: "Low", label: "Low" },
];

export function filterListing(products: StockedProduct[], f: ListingFilters): StockedProduct[] {
  const q = f.search.trim().toLowerCase();
  return products.filter(
    (p) =>
      (!q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q)) &&
      (!f.category || p.cat === f.category) &&
      (!f.stockStatus || stockStatus(p.stock) === f.stockStatus),
  );
}
