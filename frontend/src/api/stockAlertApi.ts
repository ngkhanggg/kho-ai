import { StockAlert } from "@/types/stockalert";

const MOCK_ALERTS: StockAlert[] = [
  {
    id: "a1",
    productId: "p1",
    productName: "Coca-Cola 330ml",
    sku: "5449000000996",
    status: "OutOfStock",
    units: 0,
    reorderAt: 3,
    limitedData: false,
    read: false,
    createdAt: "2026-12-14T23:59:00",
  },
  {
    id: "a2",
    productId: "p2",
    productName: "Hao Hao Noodles",
    sku: "8934563138165",
    status: "Low",
    units: 2,
    reorderAt: 3,
    limitedData: false,
    read: false,
    createdAt: "2026-12-14T23:59:00",
  },
  {
    id: "a3",
    productId: "p3",
    productName: "Rice 5kg",
    sku: "8936017360015",
    status: "OverStock",
    units: 121,
    reorderAt: null,
    limitedData: true,
    read: false,
    createdAt: "2026-12-14T23:59:00",
  },
  {
    id: "a4",
    productId: "p4",
    productName: "Sugar 1kg",
    sku: "8934673573008",
    status: "Low",
    units: 1,
    reorderAt: 3,
    limitedData: false,
    read: true,
    createdAt: "2026-12-14T23:59:00",
  },
];

// Fake API call. Replace when BE is ready

export const stockAlertsApi = {
  list: async (_signal?: AbortSignal): Promise<StockAlert[]> => MOCK_ALERTS,
  markRead: async (_ids: string[]): Promise<void> => {},
};
