import { Outlet } from "react-router-dom";
import Sidebar from "@/components/layout/Sidebar";
import ToastProvider from "@/components/toast/ToastProvider";

export default function AppLayout() {
  return (
    <ToastProvider>
      <div className="flex min-h-screen bg-surface">
        <Sidebar />
        <main className="flex-1 p-8">
          <Outlet />
        </main>
      </div>
    </ToastProvider>
  );
}
