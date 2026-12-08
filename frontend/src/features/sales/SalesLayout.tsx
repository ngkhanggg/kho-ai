import { Outlet } from "react-router-dom"
import PageHeading from "../../components/PageHeading"
import TabBar from "../../components/TabBarLink"

export default function SalesLayout() {
    return (
        <div className="flex flex-col justify-end gap-10">
            <PageHeading title="Sales" />
            {/* <TabBar tabs={inventoryTabs} /> */}

            {/* Where the pages render */}
            <Outlet />
        </div>
    )
}