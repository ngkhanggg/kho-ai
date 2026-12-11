import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { setUnauthorizedHandler } from "../../lib/http";
import { clearToken, getToken } from "../../lib/token";
import Modal from "./Modal";

export default function SessionExpiredModal() {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    setUnauthorizedHandler(() => {
        if (getToken()) setOpen(true);
    });
    return () => setUnauthorizedHandler(null);
  }, []);

  const signInAgain = () => {
    clearToken();
    setOpen(false);
    navigate("/signin", { replace: true });
  };

  return (
    <Modal open={open} onClose={() => {}}>
      <h2 className="text-xl font-semibold">Session Expired.</h2>
      <p className="mt-2">Please sign in again to continue.</p>
      <div className="mt-6 flex justify-end">
        {/* TODO: change to ButtonWithoutIcon component when merged */}
        <button className="bg-primary" onClick={signInAgain}>
            Sign In Again
        </button>
      </div>
    </Modal>
  );
}