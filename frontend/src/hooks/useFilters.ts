import { useState } from "react";
import { usePageParam } from "@/hooks/usePageParam";

// Filter state for any table. Changing a filter always returns to page 1,
// because the current page may not exist in the filtered result.
export function useFilters<F extends object>(empty: F) {
  const [filters, setFilters] = useState<F>(empty);
  const { goTo } = usePageParam();

  const update = (patch: Partial<F>) => {
    setFilters((f) => ({ ...f, ...patch }));
    goTo(1, { replace: true });
  };

  const reset = () => {
    setFilters(empty);
    goTo(1, { replace: true });
  }

  // Object: filter object
  const isDirty = (Object.keys(empty) as (keyof F)[]).some(
    (key) => filters[key] !== empty[key],
  );

  return { filters, update, reset, isDirty };
}
