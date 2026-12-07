// TODO: Replace the hook with axios

import { type DependencyList, useEffect, useRef, useState } from "react";
import { errorMessage, isAbortError } from "../lib/apiErrors";

/**
 * Runs `load` on mount and whenever `deps` change; aborts the previous request.
 * Keeps the previous `data` while a new request is loading (no flicker).
 * Call `reload()` after a mutation to fetch again.
 *
 *   const { data, loading, error, reload } = useFetch((signal) => api.get<X[]>(url, signal));
 *   const { data } = useFetch((signal) => fetchPage(filters, page, signal), [filters, page]);
 */
export function useFetch<T>(
  load: (signal: AbortSignal) => Promise<T>,
  deps: DependencyList = [],
) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);

  // Always call the latest `load` without making it an effect dependency
  const loadRef = useRef(load);
  loadRef.current = load;

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(null);

    loadRef
      .current(controller.signal)
      .then(setData)
      .catch((e) => {
        if (!isAbortError(e)) setError(errorMessage(e));
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, version]);

  return { data, loading, error, reload: () => setVersion((v) => v + 1) };
}
