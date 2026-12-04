import { useLocation, useNavigate } from "react-router-dom";

const tabs = [
  { label: "Inventory Listing", path: "/inventory/listing" },
  { label: "Inventory History", path: "/inventory/history" },
];

export default function InventoryNav() {
  const navigate = useNavigate();
  const { pathname } = useLocation();

  return (
    <>
      <div className="-mx-8 px-8 pt-8 border-b flex gap-6 text-primary">
        {tabs.map((tab) => (
          <button
            key={tab.path}
            className={`px-4 py-2 ${
              pathname === tab.path ? "inventory-selected" : ""
            }`}
            onClick={() => navigate(tab.path)}
          >
            {tab.label}
          </button>
        ))}
      </div>
    </>
  );
}
