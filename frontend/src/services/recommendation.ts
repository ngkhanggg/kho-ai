import type { Recommendation, UnavailableReason } from "@/types/recommendation";

export const REASON_LABEL: Record<UnavailableReason, string> = {
  MISSING_STOCK: "Stock count missing",
  FORECAST_UNAVAILABLE: "No forecast yet",
  MISSING_SAFETY_STOCK: "Safety stock missing",
};

const REASON_ORDER: UnavailableReason[] = [
  "MISSING_STOCK",
  "FORECAST_UNAVAILABLE",
  "MISSING_SAFETY_STOCK",
];

// Lower = higher in the table
function rank(r: Recommendation): number {
  if (r.status === "available") {
    if (r.suggested === 0) return 2;
    return r.limitedData ? 1 : 0;
  }
  const reason = r.reason ? REASON_ORDER.indexOf(r.reason) : -1;
  return 3 + (reason === -1 ? REASON_ORDER.length : reason);
}

// To restock -> to restock (limited data) -> nothing needed -> unavailable, by missing value.
// Rows of the same kind keep the API's order (sort is stable).
export const sortRecommendations = (items: Recommendation[]): Recommendation[] =>
  [...items].sort((a, b) => rank(a) - rank(b));
