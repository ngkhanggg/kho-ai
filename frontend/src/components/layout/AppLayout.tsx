import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import ToastProvider from "../toast/ToastProvider";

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
