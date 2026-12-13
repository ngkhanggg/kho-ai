import { LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import SidebarLink from "./SidebarLink";
import { bottomNav, mainNav } from "./navItems";
import { useAuth } from "../../features/auth/AuthContext";
import { useEffect, useState } from "react";
import { SessionResponse } from "../../features/auth/types/types";
import Modal from "../modals/Modal";

export default function Sidebar() {
    const navigate = useNavigate();
    const [confirmOpen, setConfirmOpen] = useState(false);
    const { session, logout } = useAuth();

    async function handleLogOut() {
    await logout();
    setConfirmOpen(false);
    navigate("/signin");
    }

    return (
        <aside className="sticky top-0 flex h-screen w-58 shrink-0 flex-col bg-surface-dim px-4 pb-6">
            {/* Logo + brand name */}
            <div className="flex h-20 items-end gap-4 border-b border-outline-variant px-4 pb-3">
                {/* Placeholder logo */}
                <div className="size-10 bg-on-surface"></div> 

                <div className="flex flex-col ">
                    <span className="text-lg font-bold text-primary">KhoAI</span>
                    <span className="text-xs ">{session?.email}</span>
                </div>

            </div>

            {/* Main Menu */}
            <nav className="mt-12 flex flex-col gap-6">
                {mainNav.map((item) => (
                    <SidebarLink key={item.to} {...item} />
                ))}
            </nav>

            {/* Bottom menu */}
            <div className="mt-auto border-t border-outline-variant gap-6">
                {bottomNav.map((item) => (
                    <SidebarLink key={item.to} {...item} />
                ))}

                <button
                type="button"
                onClick={() => setConfirmOpen(true)}
                className="flex h-12 w-full cursor-pointer items-center gap-3 rounded-xl px-4 text-sm font-medium text-error transition-colors hover:bg-error-container"
                >
                    <LogOut size={24} />
                    Log Out
                </button>
            </div>
            <Modal open={confirmOpen} onClose={() => setConfirmOpen(false)} className="flex flex-col gap-2 items-center justify-center">
                <LogOut size={40} />
                <h2 className="text-xl font-semibold ">Log Out</h2>
                <p className="mt-2">Are you sure you want to log out?</p>
                <div className="mt-6 flex justify-end gap-3">
                    {/* TODO: replace with button components when merge */}
                    <button className="px-4 py-3 rounded-lg border border-outline text-sm font-semibold hover:bg-surface-container-high" onClick={() => setConfirmOpen(false)}>Cancel</button>
                    <button className="px-4 py-3 rounded-lg text-sm font-semibold bg-primary hover:bg-primary-container text-white-text hover:text-on-surface" onClick={handleLogOut}>Log Out</button>
                </div>
            </Modal>
        </aside>
    )
}
