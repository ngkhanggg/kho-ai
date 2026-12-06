export interface Product {
  id: string;
  name: string;
  sku: string;
  cat: string;
  price: number;
  description: string;
  status: string;
  img: string;
  stock?: number;
}