import { InventoryHistoryRow } from "./api/inventoryHistoryApi";

// ---------- Inventory Listing ----------

export const gMVNImageUrl = "https://cdn.hstatic.net/products/200001113747/artwork-3_1c58cabdfda84aa5aa9f99147b92a360_e66ce45a86484b17ab844e376994a043_master.jpg";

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



export const inventoryHistoryData: InventoryHistoryRow[] = [
  { id: "c2ed408c-ad56-5f82-8cef-973ec6ac887a", productId: "be62497b-009a-5189-9e1b-61a577a24392", productName: "Arabica Coffee Beans 1kg", imageUrl: gMVNImageUrl, sku: "8930001001", type: "increase", previous: 47, changed: 20, current: 67, dateTime: "2026-11-30T09:15:00" },
  { id: "c8c1c64c-d20b-5956-8599-419c1c961985", productId: "053895b0-68a8-5de4-bb60-6a8440edc294", productName: "Green Tea Bags 100pcs", imageUrl: gMVNImageUrl, sku: "8930001002", type: "decrease", previous: 15, changed: -7, current: 8, dateTime: "2026-11-30T10:42:00" },
  { id: "a747b363-8513-5d38-8a6a-0fa8c7d53183", productId: "be6c168a-6475-5591-9e7a-4a685dcb607d", productName: "Instant Noodles Pack", imageUrl: gMVNImageUrl, sku: "8930001003", type: "increase", previous: 70, changed: 50, current: 120, dateTime: "2026-11-29T14:05:00" },
  { id: "f3e52984-9839-5c51-9dde-93e03a0ec4ef", productId: "ac4ed316-364a-5f51-8154-7d0aa6f3b5d3", productName: "Jasmine Rice 5kg", imageUrl: gMVNImageUrl, sku: "8930001004", type: "decrease", previous: 52, changed: -7, current: 45, dateTime: "2026-11-29T16:30:00" },
  { id: "d90fda69-efd6-5e9b-a06e-ca0c2858dde7", productId: "ec214abe-fceb-52c9-a40c-872e87247ae9", productName: "Fish Sauce 500ml", imageUrl: gMVNImageUrl, sku: "8930001005", type: "set", previous: 18, changed: -3, current: 15, dateTime: "2026-11-28T08:50:00" },
  { id: "17dc99ad-b7b3-5154-9c0c-cdd9722f00ea", productId: "5cff3f47-076f-52aa-ae10-4e888a077918", productName: "Soy Sauce 1L", imageUrl: gMVNImageUrl, sku: "8930001006", type: "increase", previous: 38, changed: 50, current: 88, dateTime: "2026-11-28T11:20:00" },
  { id: "5e683a66-80f7-5294-bb5c-fe55e797bcf2", productId: "97e7c05c-3dc2-5bdf-a74c-135ab9e43ae9", productName: "Dish Soap 750ml", imageUrl: gMVNImageUrl, sku: "8930001007", type: "decrease", previous: 60, changed: -8, current: 52, dateTime: "2026-11-27T13:10:00" },
  { id: "bbdb88ec-b874-5001-a8b6-339f685103fc", productId: "4c519a22-d628-5514-a8a7-ff2e4ebe1a2f", productName: "Laundry Detergent 3kg", imageUrl: gMVNImageUrl, sku: "8930001008", type: "decrease", previous: 14, changed: -8, current: 6, dateTime: "2026-11-27T15:45:00" },
  { id: "3a70a5e7-fb8d-5c2c-9baa-c9d8086b0c32", productId: "38c80639-24ba-5d28-9548-be3a59dabdd1", productName: "Bottled Water 500ml x24", imageUrl: gMVNImageUrl, sku: "8930001009", type: "increase", previous: 130, changed: 100, current: 230, dateTime: "2026-11-26T09:00:00" },
  { id: "4f450129-1316-5cfb-9ecb-f34bd64ff0b7", productId: "35b400b2-bb64-57c4-b313-cbdcdfcfe069", productName: "Cooking Oil 2L", imageUrl: gMVNImageUrl, sku: "8930001010", type: "set", previous: 75, changed: -2, current: 73, dateTime: "2026-11-26T17:25:00" },
  { id: "e536f58d-6d64-595a-87c7-4f12fa7c8e43", productId: "78ab1fe6-a378-5862-ad9f-e8bf9ca0cfad", productName: "Toothpaste 150g", imageUrl: gMVNImageUrl, sku: "8930001011", type: "increase", previous: 100, changed: 40, current: 140, dateTime: "2026-11-25T10:30:00" },
  { id: "200fd988-2786-50f1-9f24-6da58dbbc145", productId: "b463b426-3c34-52fc-8d99-cf00a97e64a1", productName: "Shampoo 400ml", imageUrl: gMVNImageUrl, sku: "8930001012", type: "decrease", previous: 41, changed: -7, current: 34, dateTime: "2026-11-25T12:15:00" },
];