export type AlertStatus = "OutOfStock" | "Low" | "OverStock";

export type StockAlert = {
  id: string;
  productId: string;
  productName: string;
  sku: string;
  status: AlertStatus;
  units: number;
  reorderAt: number | null;
  limitedData: boolean;
  read: boolean;
  createdAt: string;
};

export type StockAlertFilters = {
  search: string;
  status: AlertStatus | "";
};
