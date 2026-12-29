import khoaiIcon from "@/assets/khoai-icon.svg";
import { LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import SidebarLink from "@/components/layout/SidebarLink";
import { bottomNav, mainNav } from "@/components/layout/navItems";
import { useState } from "react";
import { useAuth } from "@/components/auth/AuthContext";
import Modal from "@/components/modals/Modal";
import { errorMessage } from "@/lib/apiErrors";

export default function Sidebar() {
    const navigate = useNavigate();
    const { session, logout } = useAuth();
    const [confirmOpen, setConfirmOpen] = useState(false);
    const [pending, setPending] = useState(false);
    const [error, setError] = useState("");
    if (!session || typeof session !== "object") return null;

    function closeDialog() {
        if (pending) return;
        setConfirmOpen(false);
        setError("");
    }

    async function handleLogOut() {
        setPending(true);
        setError("");
        try {
            await logout();
            navigate("/signin", { replace: true });
        } catch (err) {
            setError(errorMessage(err));
        } finally {
            setPending(false);
        }
    }

    return (
        <aside className="sticky top-0 flex h-screen w-58 shrink-0 flex-col bg-surface-dim px-4 pb-6">
            {/* Logo + brand name */}
            <div className="flex h-20 items-end gap-4 border-b border-outline-variant px-4 pb-3">
                <img src={khoaiIcon} alt="" className="size-10 shrink-0" />

                <div className="flex min-w-0 flex-col">
                    <span className="text-lg font-bold text-primary">KhoAI</span>
                    <span className="truncate text-xs" title={session.email}>{session.email}</span>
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
            {confirmOpen && (
                <Modal open onClose={closeDialog}>
                    <div role="dialog" aria-modal="true" aria-labelledby="logout-title">
                        <h2 id="logout-title" className="text-xl font-semibold">Log Out</h2>
                        <p className="mt-2">Are you sure you want to log out?</p>
                        {error && <p role="alert" className="mt-2 text-error">{error}</p>}
                        <div className="mt-6 flex justify-end gap-3">
                            <button autoFocus className="button-hollowed" disabled={pending} onClick={closeDialog}>Cancel</button>
                            <button className="button-error" disabled={pending} onClick={handleLogOut}>Log Out</button>
                        </div>
                    </div>
                </Modal>
            )}
        </aside>
    )
}
