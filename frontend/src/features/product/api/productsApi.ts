import { api } from "../../../lib/http";
import type { Product, ProductId } from "../types/types";
import { gMVNImageUrl } from "../../../assets/mockData";

const BASE = "/api/v1/products";

export type ApiProduct = {
  product_id: ProductId;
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
    img: gMVNImageUrl,
  };
}

export const productsApi = {
  // Returns UI-shaped Product[]
  list: (signal?: AbortSignal, { includeInactive = false } = {}) => {
    const url = includeInactive ? `${BASE}?include_inactive=true` : BASE;
    return api.get<ApiProduct[]>(url, signal).then((ps) => ps.map(toProduct));
  },
  create: (data: ProductPayload) => api.post<ApiProduct>(BASE, data),
  update: (id: ProductId, data: Partial<ProductPayload>) =>
    api.patch<ApiProduct>(`${BASE}/${id}`, data),
  deactivate: (id: ProductId) => api.delete(`${BASE}/${id}`),
};
