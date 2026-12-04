import { useSearchParams } from "react-router-dom";

export default function usePageParam<T>(param = "page") {
  const [searchParams, setSearchParams] = useSearchParams();

//   Derived page from URL
  const raw = Number(searchParams.get(param));
  const page =
    Number.isInteger(raw) && raw >= 1 ? raw : 1;

  const goTo = (p: number) => {
    setSearchParams((prev) => {
      const params = new URLSearchParams(prev);
      if (p === 1) params.delete(param);
      else params.set(param, String(p));
      return params;
    });
  };

  return { page, goTo };
}