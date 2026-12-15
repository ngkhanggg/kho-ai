import { Outlet } from "react-router-dom"
import PageHeading from "../ui/PageHeading"
import TabBar from "../ui/TabBarLink"
import { salesTabs } from "./salesTab"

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