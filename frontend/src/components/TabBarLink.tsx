import { NavLink } from "react-router-dom";

export type TabItem = { label: string; to: string };

export default function TabBar({ tabs }: { tabs: TabItem[] }) {
    return (
        <nav aria-label="Tabs" className="-mx-8 px-8 flex gap-6 border-b border-outline">
            {tabs.map((tab) => (
                <NavLink
                key={tab.to}
                to={tab.to}
                className={({ isActive }) => 
                    `rounded-t-2xl px-4 py-3 text-sm ${
                        isActive
                        ? "bg-primary text-white-text"
                        : "text-primary hover:bg-primary-container"
                    }`
                } 
                >
                  {tab.label}  
                </NavLink>
            ))}
        </nav>
    )
}
