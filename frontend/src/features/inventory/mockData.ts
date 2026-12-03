// ---------- Inventory Listing ----------

const gMVNImageUrl = "https://cdn.hstatic.net/products/200001113747/artwork-3_1c58cabdfda84aa5aa9f99147b92a360_e66ce45a86484b17ab844e376994a043_master.jpg";

export type StockStatus = "Normal" | "Low";

export type InventoryListingRow = {
  productId: number;
  productName: string;
  imageUrl: string;
  sku: string;
  category: string;
  stockQuantity: number;
  stockStatus: StockStatus;
};

export const inventoryListingData: InventoryListingRow[] = [
  { productId: 1,  productName: "Arabica Coffee Beans 1kg",  imageUrl: gMVNImageUrl,  sku: "8930001001", category: "Beverages",     stockQuantity: 67,  stockStatus: "Normal" },
  { productId: 2,  productName: "Green Tea Bags 100pcs",     imageUrl: gMVNImageUrl,  sku: "8930001002", category: "Beverages",     stockQuantity: 8,   stockStatus: "Low" },
  { productId: 3,  productName: "Instant Noodles Pack",      imageUrl: gMVNImageUrl,  sku: "8930001003", category: "Food",          stockQuantity: 120, stockStatus: "Normal" },
  { productId: 4,  productName: "Jasmine Rice 5kg",          imageUrl: gMVNImageUrl,  sku: "8930001004", category: "Food",          stockQuantity: 45,  stockStatus: "Normal" },
  { productId: 5,  productName: "Fish Sauce 500ml",          imageUrl: gMVNImageUrl,  sku: "8930001005", category: "Condiments",    stockQuantity: 15,  stockStatus: "Low" },
  { productId: 6,  productName: "Soy Sauce 1L",              imageUrl: gMVNImageUrl,  sku: "8930001006", category: "Condiments",    stockQuantity: 88,  stockStatus: "Normal" },
  { productId: 7,  productName: "Dish Soap 750ml",           imageUrl: gMVNImageUrl,  sku: "8930001007", category: "Household",     stockQuantity: 52,  stockStatus: "Normal" },
  { productId: 8,  productName: "Laundry Detergent 3kg",     imageUrl: gMVNImageUrl,  sku: "8930001008", category: "Household",     stockQuantity: 6,   stockStatus: "Low" },
  { productId: 9,  productName: "Bottled Water 500ml x24",   imageUrl: gMVNImageUrl,  sku: "8930001009", category: "Beverages",     stockQuantity: 230, stockStatus: "Normal" },
  { productId: 10, productName: "Cooking Oil 2L",            imageUrl: gMVNImageUrl, sku: "8930001010", category: "Food",          stockQuantity: 73,  stockStatus: "Normal" },
  { productId: 11, productName: "Toothpaste 150g",           imageUrl: gMVNImageUrl, sku: "8930001011", category: "Personal Care", stockQuantity: 140, stockStatus: "Normal" },
  { productId: 12, productName: "Shampoo 400ml",             imageUrl: gMVNImageUrl, sku: "8930001012", category: "Personal Care", stockQuantity: 34,  stockStatus: "Normal" },
];

// ---------- Inventory History ----------

export type TransactionType = "Stock In" | "Stock Out" | "Stock Correction";

export type InventoryHistoryRow = {
  productId: number;
  productName: string;
  imageUrl: string;
  sku: string;
  type: TransactionType;
  previous: number;
  changed: number; // signed: positive = added, negative = removed
  current: number;
  dateTime: string; // ISO string, format it when rendering
};

export const inventoryHistoryData: InventoryHistoryRow[] = [
  { productId: 1,  productName: "Arabica Coffee Beans 1kg", imageUrl: gMVNImageUrl,  sku: "8930001001", type: "Stock In",         previous: 47,  changed: 20,  current: 67,  dateTime: "2026-11-30T09:15:00" },
  { productId: 2,  productName: "Green Tea Bags 100pcs",    imageUrl: gMVNImageUrl,  sku: "8930001002", type: "Stock Out",        previous: 15,  changed: -7,  current: 8,   dateTime: "2026-11-30T10:42:00" },
  { productId: 3,  productName: "Instant Noodles Pack",     imageUrl: gMVNImageUrl,  sku: "8930001003", type: "Stock In",         previous: 70,  changed: 50,  current: 120, dateTime: "2026-11-29T14:05:00" },
  { productId: 4,  productName: "Jasmine Rice 5kg",         imageUrl: gMVNImageUrl,  sku: "8930001004", type: "Stock Out",        previous: 52,  changed: -7,  current: 45,  dateTime: "2026-11-29T16:30:00" },
  { productId: 5,  productName: "Fish Sauce 500ml",         imageUrl: gMVNImageUrl,  sku: "8930001005", type: "Stock Correction", previous: 18,  changed: -3,  current: 15,  dateTime: "2026-11-28T08:50:00" },
  { productId: 6,  productName: "Soy Sauce 1L",             imageUrl: gMVNImageUrl,  sku: "8930001006", type: "Stock In",         previous: 38,  changed: 50,  current: 88,  dateTime: "2026-11-28T11:20:00" },
  { productId: 7,  productName: "Dish Soap 750ml",          imageUrl: gMVNImageUrl,  sku: "8930001007", type: "Stock Out",        previous: 60,  changed: -8,  current: 52,  dateTime: "2026-11-27T13:10:00" },
  { productId: 8,  productName: "Laundry Detergent 3kg",    imageUrl: gMVNImageUrl,  sku: "8930001008", type: "Stock Out",        previous: 14,  changed: -8,  current: 6,   dateTime: "2026-11-27T15:45:00" },
  { productId: 9,  productName: "Bottled Water 500ml x24",  imageUrl: gMVNImageUrl,  sku: "8930001009", type: "Stock In",         previous: 130, changed: 100, current: 230, dateTime: "2026-11-26T09:00:00" },
  { productId: 10, productName: "Cooking Oil 2L",           imageUrl: gMVNImageUrl, sku: "8930001010", type: "Stock Correction", previous: 75,  changed: -2,  current: 73,  dateTime: "2026-11-26T17:25:00" },
  { productId: 11, productName: "Toothpaste 150g",          imageUrl: gMVNImageUrl, sku: "8930001011", type: "Stock In",         previous: 100, changed: 40,  current: 140, dateTime: "2026-11-25T10:30:00" },
  { productId: 12, productName: "Shampoo 400ml",            imageUrl: gMVNImageUrl, sku: "8930001012", type: "Stock Out",        previous: 41,  changed: -7,  current: 34,  dateTime: "2026-11-25T12:15:00" },
];