import { useSearchParams } from "react-router-dom";

// The current page lives in the URL (?page=3), so it survives refresh and back/forward.
export function usePageParam(param = "page") {
  const [searchParams, setSearchParams] = useSearchParams();

  const raw = Number(searchParams.get(param));
  const page = Number.isInteger(raw) && raw >= 1 ? raw : 1;

  const goTo = (p: number, opts?: { replace?: boolean }) => {
    setSearchParams((prev) => {
      const params = new URLSearchParams(prev);
      if (p === 1) params.delete(param);
      else params.set(param, String(p));
      return params;
    },
  {
    replace: opts?.replace
  });
  };

  return { page, goTo };
}
