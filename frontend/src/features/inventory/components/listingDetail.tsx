import type { Field } from "../../../components/DetailSideModal";
import type { StockedProduct } from "../types/listingTypes";
import { Link } from "react-router-dom";
import { historyPathFor } from "../services/historyLink";

export const listingDetailFields: Field<StockedProduct>[] = [
  { label: "Product Name", render: (p) => p.name },
  { label: "SKU", render: (p) => p.sku },
  { label: "Current Stock Quantity", render: (p) => p.stock },
  {
    label: "Inventory History",
    render: (p) => (
      <Link
        to={historyPathFor(p)}
        className="inline-block w-fit rounded-xl border-1 bg-secondary-container px-3 py-2 text-on-secondary-container"
      >
        See History
      </Link>
    ),
  },
];
