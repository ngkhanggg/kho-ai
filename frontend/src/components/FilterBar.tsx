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

type FilterProps = {
  label: string;
  value: string;
  onChange: (v: string) => void;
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

export function SelectFilter({
  label,
  options,
  value,
  onChange,
}: FilterProps & { options: string[] }) {
  return (
    <FilterShell icon={<Filter size={24} />}>
      <span>{label}</span>
      <span className="flex-1">{value || "All"}</span>
      <ChevronDown size={20} />
      <select
        aria-label={label}
        className="absolute inset-0 h-full w-full cursor-pointer opacity-0"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        <option value="" className="text-sm bg-surface text-on-surface">
          All
        </option>
        {options.map((o) => (
          <option
            key={o}
            value={o}
            className="text-sm bg-surface text-on-surface"
          >
            {o}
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
