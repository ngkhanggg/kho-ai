import { fetchMockRecommendations } from "@/assets/recommendationsMock";
import type {
  Recommendation,
  RecommendationList,
  UnavailableReason,
} from "@/types/recommendation";

export type ApiRecommendation = {
  product_id: string;
  product_name: string;
  sku: string;
  current_stock: number | null;
  forecast_demand: number | null;
  safety_stock: number | null;
  suggested_quantity: number | null;
  forecast_quality: "VALID" | "LIMITED_DATA" | "UNAVAILABLE";
  unavailable_reason: UnavailableReason | null;
};

export type ApiRecommendationSnapshot = {
  forecast_period: string;
  items: ApiRecommendation[];
};

function toRecommendation(r: ApiRecommendation): Recommendation {
  const base = { id: r.product_id, name: r.product_name, sku: r.sku };
  const {
    current_stock: stock,
    forecast_demand: demand,
    safety_stock: safetyStock,
    suggested_quantity: suggested,
  } = r;

  if (stock === null || demand === null || safetyStock === null || suggested === null) {
    return { ...base, status: "unavailable", stock, demand, safetyStock, reason: r.unavailable_reason };
  }
  return {
    ...base,
    status: "available",
    stock,
    demand,
    safetyStock,
    suggested,
    limitedData: r.forecast_quality === "LIMITED_DATA",
  };
}

export const recommendationsApi = {
  // TODO: when the endpoint exists (docs/KHOAI-66-API.md), replace the mock with
  // api.get<ApiRecommendationSnapshot>("/api/v1/recommendations", signal)
  async list(signal?: AbortSignal): Promise<RecommendationList> {
    const snapshot = await fetchMockRecommendations(signal);
    return {
      period: snapshot.forecast_period,
      items: snapshot.items.map(toRecommendation),
    };
  },
};
