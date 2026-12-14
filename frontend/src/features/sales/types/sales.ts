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