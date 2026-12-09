// src/features/sales/hooks/useProductListing.ts
import { useMemo } from "react";
import { useFetch } from "../../../hooks/useFetch";
import { productsApi } from "../../product/api/productsApi";
import type { Product } from "../../product/types/types";
import type { SalesRecordingRow } from "../types/sales";

export type ProductFilters = { search: string };

const toRecordingRow = (p: Product): SalesRecordingRow => ({
  id: p.id,
  productId: p.id,
  productName: p.name,
  sku: p.sku,
  imageUrl: p.img,
  unitPrice: p.price,
  availableStock: 0,
});

export function useProductListing(filters: ProductFilters, page: number, pageSize = 10) {
  const { data, loading, error } = useFetch((signal) => productsApi.list(signal), []);

  const { rows, hasNext } = useMemo(() => {
    const q = filters.search.trim().toLowerCase();
    const matches = (data ?? []).filter(
      (p) => !q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q),
    );
    const start = (page - 1) * pageSize;
    return {
      rows: matches.slice(start, start + pageSize).map(toRecordingRow),
      hasNext: matches.length > start + pageSize,
    };
  }, [data, filters.search, page, pageSize]);
  const allRows = useMemo(() => (data ?? []).map(toRecordingRow), [data]);
  return { rows, hasNext, loading, allRows, error };
}