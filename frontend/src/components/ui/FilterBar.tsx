import { Filter, CalendarDays, Search, ChevronDown } from "lucide-react";
import { type MouseEvent, type ReactNode, useRef } from "react";

type SearchBarProps = {
  value: string;
  onChange: (v: string) => void;
};

type FilterShellProps = {
  icon: ReactNode;
  children: ReactNode;
  onClick?: (e: MouseEvent<HTMLLabelElement>) => void;
};

type FilterProps<T extends string = string> = {
  label: string;
  value: T | "";
  onChange: (v: T | "") => void;
};

function FilterShell({ icon, children, onClick }: FilterShellProps) {
  return (
    <label
      onClick={onClick}
      className="group relative flex items-center gap-3 rounded-lg px-4 py-3 transition-colors cursor-pointer
                 bg-secondary-container text-on-secondary-container
                 hover:bg-surface-container
                 focus-within:bg-surface-container"
    >
      {icon}
      {children}
    </label>
  );
}

export function SearchBar({ value, onChange }: SearchBarProps) {
  return (
    <FilterShell icon={<Search size={24}></Search>}>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Search by product name or SKU"
        className="min-w-0 flex-1 bg-transparent text-inherit outline-none"
      />
    </FilterShell>
  );
}

export type Option<T extends string = string> = { value: T; label: string };

// Unique, sorted options from any list of strings (e.g. the categories found in the data)
export const toOptions = (values: string[]): Option[] =>
  [...new Set(values)]
    .filter(Boolean)
    .sort()
    .map((v) => ({ value: v, label: v }));

// Same top bar on every list page: search on the left, the page's own filters on the right.
export function FilterToolbar({
  search,
  onSearchChange,
  children,
}: {
  search: string;
  onSearchChange: (v: string) => void;
  children: ReactNode;
}) {
  return (
    <section className="flex flex-row items-center justify-between">
      <SearchBar value={search} onChange={onSearchChange} />
      <div className="flex flex-row gap-6">{children}</div>
    </section>
  );
}

export function SelectFilter<T extends string>({
  label,
  options,
  value,
  onChange,
}: FilterProps<T> & { options: Option<T>[] }) {
  const selectedLabel = options.find((o) => o.value === value)?.label ?? "All";
  return (
    <FilterShell icon={<Filter size={24} />}>
      <span>{label}</span>
      <span className="flex-1">{selectedLabel}</span>
      <ChevronDown size={20} />
      <select
        aria-label={label}
        className="absolute inset-0 h-full w-full cursor-pointer opacity-0"
        value={value}
        onChange={(e) => onChange(e.target.value as T | "")}
      >
        <option value="" className="text-sm bg-surface text-on-surface">
          All
        </option>
        {options.map((o) => (
          <option
            key={o.value}
            value={o.value}
            className="text-sm bg-surface text-on-surface"
          >
            {o.label}
          </option>
        ))}
      </select>
    </FilterShell>
  );
}

export function DateFilter({ label, value, onChange }: FilterProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const openPicker = (e: MouseEvent<HTMLLabelElement>) => {
    if (e.target === inputRef.current) return;
    try {
      inputRef.current?.showPicker();
    } catch {
      // Nothing here
    }
  };
  return (
    <FilterShell icon={<CalendarDays size={24} />} onClick={openPicker}>
      <span className="text-sm text-on-secondary-container">{label}</span>
      <input
        ref={inputRef}
        aria-label={label}
        className="bg-transparent text-inherit cursor-pointer [&::-webkit-calendar-picker-indicator]:hidden"
        type="date"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </FilterShell>
  );
}
