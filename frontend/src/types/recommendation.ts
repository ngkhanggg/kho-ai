export type UnavailableReason =
  | "MISSING_STOCK"
  | "FORECAST_UNAVAILABLE"
  | "MISSING_SAFETY_STOCK";

type Base = { id: string; name: string; sku: string };

export type AvailableRecommendation = Base & {
  status: "available";
  stock: number;
  demand: number;
  safetyStock: number;
  suggested: number;
  limitedData: boolean;
};

// null = missing, which is not the same as 0
export type UnavailableRecommendation = Base & {
  status: "unavailable";
  stock: number | null;
  demand: number | null;
  safetyStock: number | null;
  reason: UnavailableReason | null;
};

export type Recommendation = AvailableRecommendation | UnavailableRecommendation;

export type RecommendationList = {
  period: string; // "2027-01"
  items: Recommendation[];
};
