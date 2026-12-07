import type { StockStatus } from "../types/listingTypes";

// Placeholder rule: the mock data treats 15 as Low and 34 as Normal.
// Confirm the real threshold with the team / backend.
export const LOW_STOCK_THRESHOLD = 20;

export const stockStatus = (stock: number): StockStatus =>
  stock < LOW_STOCK_THRESHOLD ? "Low" : "Normal";
