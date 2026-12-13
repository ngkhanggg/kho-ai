import { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { setUnauthorizedHandler } from "../../lib/http";
import Modal from "./Modal";
import { useAuth } from "../../features/auth/AuthContext";

export default function SessionExpiredModal() {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const { isAuthenticated, logout } = useAuth();

  const isLoggedIn = useRef(false);
  isLoggedIn.current = !!isAuthenticated;

  useEffect(() => {
    setUnauthorizedHandler(() => {
      if (isLoggedIn.current) setOpen(true);
    });
    return () => setUnauthorizedHandler(null);
  }, []);

  return (
    <Modal open={open} onClose={() => {}}>
      <h2 className="text-xl font-semibold">Session Expired.</h2>
      <p className="mt-2">Please sign in again to continue.</p>
      <div className="mt-6 flex justify-end">
        {/* TODO: change to ButtonWithoutIcon component when merged */}
        <button
          className="bg-primary"
          onClick={async () => {
            await logout();
            navigate("/signin");
          }}
        >
          Sign In Again
        </button>
      </div>
    </Modal>
  );
}
