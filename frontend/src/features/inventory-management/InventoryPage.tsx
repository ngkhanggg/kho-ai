import { Outlet } from "react-router-dom";
import InventoryNav from "../../components/inventory/InventoryNav";

export default function InventoryPage({ title }: { title: string }) {
  return (
    <div>
      <h1 className="font-bold text-3xl">{title}</h1>
      <InventoryNav />
      <Outlet />
    </div>
  );
}
