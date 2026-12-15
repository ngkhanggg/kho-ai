export type SalesRecordingRow = {
  id: string;
  productId: string;
  productName: string;
  imageUrl: string;
  sku: string;
  unitPrice: number;
  availableStock: number;
};

export type CartLine = SalesRecordingRow & { quantity: number };

export type SaleSummaryRow = {
  id: number; // sale_id (integer)
  date: string; // ISO 8601, from sale_date
  itemCount: number; // number of line items
  total: number;
};

export type SaleItemRow = {
  id: number; // sale_item_id
  productId: string;
  productName: string;
  sku: string;
  imageUrl: string;
  quantity: number;
  unitPrice: number;
  subtotal: number;
};

export type SaleDetail = {
  id: number;
  date: string;
  total: number;
  items: SaleItemRow[];
};

// The API only filters by date range (no search)
export type SalesHistoryQuery = {
  from: string; // "YYYY-MM-DD" or ""
  to: string;
};
