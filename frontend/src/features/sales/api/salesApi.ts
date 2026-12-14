import { gMVNImageUrl } from "../../../assets/mockData";
import { ApiError } from "../../../lib/apiErrors";
import { dayEnd, dayStart } from "../../../lib/dateRange";
import { api } from "../../../lib/http";
import type {
  SaleDetail,
  SaleItemRow,
  SalesHistoryQuery,
  SaleSummaryRow,
} from "../types/historyTypes";

const BASE = "/api/v1/sales";

type ApiSaleSummary = {
  sale_id: number;
  shop_id: string;
  sale_date: string;
  created_at: string;
  item_count: number;
  total_amount: string;
};

type ApiSaleItem = {
  sale_item_id: number;
  product_id: string;
  product_name: string | null;
  sku: string | null;
  quantity: number;
  selling_price: string;
  subtotal: string;
};

type ApiSaleDetail = {
  sale_id: number;
  shop_id: string;
  sale_date: string;
  created_at: string;
  total_amount: string;
  items: ApiSaleItem[];
};

const toSummaryRow = (s: ApiSaleSummary): SaleSummaryRow => ({
  id: s.sale_id,
  date: s.sale_date,
  itemCount: s.item_count,
  total: Number(s.total_amount),
});

const toItemRow = (i: ApiSaleItem): SaleItemRow => ({
  id: i.sale_item_id,
  productId: i.product_id,
  productName: i.product_name ?? "—",
  sku: i.sku ?? "—",
  imageUrl: gMVNImageUrl,
  quantity: i.quantity,
  unitPrice: Number(i.selling_price),
  subtotal: Number(i.subtotal),
});

const toDetail = (s: ApiSaleDetail): SaleDetail => ({
  id: s.sale_id,
  date: s.sale_date,
  total: Number(s.total_amount),
  items: s.items.map(toItemRow),
});

export const salesApi = {
  async list(
    q: SalesHistoryQuery,
    page: number,
    pageSize: number,
    signal?: AbortSignal,
  ): Promise<{ rows: SaleSummaryRow[]; hasNext: boolean }> {
    const query = new URLSearchParams({
      sort_order: "desc",
      limit: String(pageSize + 1),
      offset: String((page - 1) * pageSize),
    });

    if (q.from) query.set("start_date", dayStart(q.from));
    if (q.to) query.set("end_date", dayEnd(q.to));

    const items = await api.get<ApiSaleSummary[]>(`${BASE}?${query}`, signal);

    return {
      rows: items.slice(0, pageSize).map(toSummaryRow),
      hasNext: items.length > pageSize,
    };
  },

  async create(
    items: { productId: string; quantity: number; sellingPrice: number }[],
  ) {
    return api.post(BASE, {
      items: items.map((i) => ({
        product_id: i.productId,
        quantity: i.quantity,
        selling_price: i.sellingPrice,
      })),
    });
  },

  // null = the sale does not exist in this shop (404). Any other failure throws.
  async get(saleId: number, signal?: AbortSignal): Promise<SaleDetail | null> {
    try {
      return toDetail(
        await api.get<ApiSaleDetail>(`${BASE}/${saleId}`, signal),
      );
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) return null;
      throw e;
    }
  },
};
