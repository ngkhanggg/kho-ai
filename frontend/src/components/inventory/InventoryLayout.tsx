import { Outlet } from "react-router-dom"
import PageHeading from "@/components/ui/PageHeading"
import { inventoryTabs } from "@/components/inventory/inventoryTabs"
import TabBar from "@/components/ui/TabBarLink"

export default function InventoryLayout() {
    return (
        <div className="flex flex-col justify-end gap-10">
            <PageHeading title="Inventory" />
            <TabBar tabs={inventoryTabs} />

            {/* Where the pages render */}
            <Outlet />
        </div>
    )
}