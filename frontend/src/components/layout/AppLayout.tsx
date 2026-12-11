import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import SessionExpiredModal from "../modals/SessionExpiredModal";

export default function AppLayout() {
  return (
    <div className="flex min-h-screen bg-surface">
      <SessionExpiredModal />
      <Sidebar />
      <main className="flex-1 p-8">
        <Outlet />
      </main>
    </div>
  );
}
