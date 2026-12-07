import type { AdjustmentType } from "../types/historyTypes";

export const ADJUSTMENT_LABEL: Record<AdjustmentType, string> = {
  increase: "Stock In",
  decrease: "Stock Out",
  set: "Stock Correction",
};

export const adjustmentOptions = (Object.keys(ADJUSTMENT_LABEL) as AdjustmentType[]).map(
  (value) => ({ value, label: ADJUSTMENT_LABEL[value] }),
);
