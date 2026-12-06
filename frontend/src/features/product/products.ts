import type { Product } from "./types/types";

const BASE = "/api/v1/products";

export type ApiProduct = {
  product_id: string;
  product_name: string;
  sku: string;
  product_category: string;
  description: string | null;
  unit_price: number | string;
  status: string;
};

type ProductPayload = {
  product_name: string;
  sku: string;
  product_category: string;
  description: string | null;
  unit_price: number;
};

export function toProduct(p: ApiProduct): Product {
  return {
    id: p.product_id,
    name: p.product_name,
    sku: p.sku,
    cat: p.product_category,
    price: Number(p.unit_price),
    description: p.description ?? "",
    status: p.status,
    img: "",
  };
}

export async function request<T>(url: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(url, {
    credentials: "include",
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? res.statusText);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export const productsApi = {
  list: () => request<ApiProduct[]>(BASE),
  create: (data: ProductPayload) =>
    request<ApiProduct>(BASE, { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: Partial<ProductPayload>) =>
    request<ApiProduct>(`${BASE}/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deactivate: (id: string) =>
    request<void>(`${BASE}/${id}`, { method: "DELETE" }),
};