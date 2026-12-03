// Data hook

import { inventoryHistoryData } from "../features/inventory/mockData";

export function useInventoryHistory() {
    return {
        rows: inventoryHistoryData,
        loading: false,
        error: null as string | null
    }
}