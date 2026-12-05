import { SearchBar, SelectFilter } from "../../../components/FilterBar";

type Option = { value: string; label: string };

type TableControlProps = {
  search: string;
  onSearchChange: (v: string) => void;
  category: string;
  onCategoryChange: (v: string) => void;
  status: string;
  onStatusChange: (v: string) => void;
  categoryOptions: Option[];
};

const STATUS_OPTIONS: Option[] = [
  { value: "active", label: "Active" },
  { value: "inactive", label: "Inactive" },
];

export default function TableControl({
  search,
  onSearchChange,
  category,
  onCategoryChange,
  status,
  onStatusChange,
  categoryOptions,
}: TableControlProps) {
  return (
    <>
      <div className="flex justify-between items-center py-4">
        <div className="flex-1">
          <SearchBar value={search} onChange={onSearchChange} />
        </div>

        <div className="flex flex-1 gap-8 justify-end">
          <SelectFilter
            label="Category:"
            options={categoryOptions}
            value={category}
            onChange={onCategoryChange}
          />
          <SelectFilter
            label="Status:"
            options={STATUS_OPTIONS}
            value={status}
            onChange={onStatusChange}
          />
        </div>
      </div>
    </>
  );
}