import { FilterToolbar, SelectFilter, type Option } from "../../components/ui/FilterBar";
import {
  STATUS_OPTIONS,
  type ProductFilters,
} from "../../services/productFilters";

type TableControlProps = {
  filters: ProductFilters;
  onChange: (patch: Partial<ProductFilters>) => void;
  categoryOptions: Option[];
};

// Search + category + status. Shared by the product list and the inventory listing.
export default function TableControl({ filters, onChange, categoryOptions }: TableControlProps) {
  return (
    <FilterToolbar search={filters.search} onSearchChange={(search) => onChange({ search })}>
      <SelectFilter
        label="Category:"
        options={categoryOptions}
        value={filters.category}
        onChange={(category) => onChange({ category })}
      />
      <SelectFilter
        label="Status:"
        options={STATUS_OPTIONS}
        value={filters.status}
        onChange={(status) => onChange({ status })}
      />
    </FilterToolbar>
  );
}
