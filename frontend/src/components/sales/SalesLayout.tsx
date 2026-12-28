import { Outlet } from "react-router-dom"
import PageHeading from "@/components/ui/PageHeading"
import TabBar from "@/components/ui/TabBarLink"
import { salesTabs } from "@/components/sales/salesTab"

export default function SalesLayout() {
    return (
        <div className="flex flex-col justify-end gap-10">
            <PageHeading title="Sales" />
            <TabBar tabs={salesTabs} />

            {/* Where the pages render */}
            <Outlet />
        </div>
    )
}