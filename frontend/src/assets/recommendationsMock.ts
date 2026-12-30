// Temporary: delete this file when GET /api/v1/recommendations exists.
// Preview the page states with ?mock=loading, ?mock=empty or ?mock=error.
import type { ApiRecommendation, ApiRecommendationSnapshot } from "@/api/recommendationsApi";
import { ApiError } from "@/lib/apiErrors";

const DELAY_MS = 600;

type Row = [
  name: string,
  sku: string,
  stock: number | null,
  demand: number | null,
  safety: number | null,
  suggested: number | null,
  quality: ApiRecommendation["forecast_quality"],
  reason: ApiRecommendation["unavailable_reason"],
];

const rows: Row[] = [
  ["Cotton T-Shirt", "CTS-001", 18, 100, 20, 102, "VALID", null],
  ["Ceramic Mug", "CMG-002", 0, 45, 10, 55, "VALID", null],
  ["Linen Shirt", "LNS-004", 4, 30, 10, 36, "LIMITED_DATA", null],
  ["Canvas Tote Bag", "CTB-003", 95, 60, 15, 0, "VALID", null],
  ["Rain Poncho", "RPN-005", 40, 15, 5, 0, "LIMITED_DATA", null],
  ["Wool Scarf", "WSC-006", null, 25, 8, null, "VALID", "MISSING_STOCK"],
  ["Denim Cap", "DNC-007", 12, null, 6, null, "UNAVAILABLE", "FORECAST_UNAVAILABLE"],
  ["Leather Belt", "LTB-008", 9, 20, null, null, "VALID", "MISSING_SAFETY_STOCK"],
  ["Bamboo Tray", "BBT-009", 7, 22, 5, 20, "VALID", null],
  ["Scented Candle", "SCD-010", 30, 64, 12, 46, "VALID", null],
  ["Travel Umbrella", "TUB-011", 1200, 2500, 300, 1600, "VALID", null],
  ["Notebook Set", "NBS-012", 25, 20, 5, 0, "VALID", null],
];

const snapshot: ApiRecommendationSnapshot = {
  forecast_period: "2027-01",
  items: rows.map(([name, sku, stock, demand, safety, suggested, quality, reason], i) => ({
    product_id: `00000000-0000-4000-8000-${String(i + 1).padStart(12, "0")}`,
    product_name: name,
    sku,
    current_stock: stock,
    forecast_demand: demand,
    safety_stock: safety,
    suggested_quantity: suggested,
    forecast_quality: quality,
    unavailable_reason: reason,
  })),
};

export function fetchMockRecommendations(signal?: AbortSignal): Promise<ApiRecommendationSnapshot> {
  const scenario = new URLSearchParams(window.location.search).get("mock");

  return new Promise((resolve, reject) => {
    signal?.addEventListener("abort", () => reject(new DOMException("Aborted", "AbortError")));
    if (scenario === "loading") return; // never settles

    setTimeout(() => {
      if (scenario === "error") reject(new ApiError(503, undefined));
      else if (scenario === "empty") resolve({ ...snapshot, items: [] });
      else resolve(snapshot);
    }, DELAY_MS);
  });
}
