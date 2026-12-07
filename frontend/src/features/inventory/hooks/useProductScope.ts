import { useSearchParams } from "react-router-dom";
import { NAME_PARAM, PRODUCT_PARAM } from "../services/historyLink";

// "Show only this product's history". Lives in the URL, so the link can be
// shared, survives refresh, and Back/Forward work.
export function useProductScope() {
  const [params, setParams] = useSearchParams();

  const clear = () =>
    setParams(
      (prev) => {
        const next = new URLSearchParams(prev);
        next.delete(PRODUCT_PARAM);
        next.delete(NAME_PARAM);
        next.delete("page");
        return next;
      },
      { replace: true },
    );

  return {
    productId: params.get(PRODUCT_PARAM) ?? "",
    productName: params.get(NAME_PARAM) ?? "",
    clear,
  };
}
