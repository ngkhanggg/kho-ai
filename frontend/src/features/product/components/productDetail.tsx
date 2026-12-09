import type { Field } from "../../../components/DetailSideModal";
import StatusChip from "../../../components/StatusChip";
import { isActive } from "../services/productFilters";
import type { Product } from "../types/types";
import { useState } from "react";
import { useFetch } from "../../../hooks/useFetch";
import { productsApi } from "../api/productsApi";

export const productDetailFields: Field<Product>[] = [
  { label: "SKU", render: (p) => p.sku },
  { label: "Price", render: (p) => `${p.price} VND` },
  { label: "Category", render: (p) => p.cat },
  {
    label: "Status",
    render: (p) =>
      isActive(p) ? (
        <StatusChip tone="safe">Active</StatusChip>
      ) : (
        <StatusChip tone="error">Inactive</StatusChip>
      ),
  },
  { label: "Description", render: (p) => p.description || "—" },
];

// Function to load image from AWS S3 for product
export function ProductDetailImage({ product }: { product: Product }) {
  const { data, loading } = useFetch((signal) =>
    productsApi.get(product.id, signal),
  );
  const [failed, setFailed] = useState(false);

  if (loading) return <p className="my-4">Loading image...</p>;

  // If image cannot be retrieved or error occured, show error
  if (!data?.image_url || failed) {
    return <p className="my-4">Image unavailable</p>;
  }

  return (
    <img
      src={data.image_url}
      alt={product.name}
      onError={() => setFailed(true)}
      className="my-4 max-h-80 w-full rounded-3xl object-contain"
    />
  );
}
