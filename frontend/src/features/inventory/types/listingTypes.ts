export type InventoryListingRow = {
  productId: number;
  productName: string;
  imageUrl: string;
  sku: string;
  category: string;
  stockQuantity: number;
  stockStatus: StockStatus;
};

export type StockStatus = "Normal" | "Low";