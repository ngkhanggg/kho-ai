// The API represents PostgreSQL BIGINT product IDs as decimal strings.
export type ProductId = `${bigint}`;

export interface Product {
  id: ProductId;
  name: string;
  sku: string;
  cat: string;
  price: number;
  description: string;
  status: string;
  img: string;
}
