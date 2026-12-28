import { useNavigate } from "react-router-dom";
import Modal from "@/components/modals/Modal";

export default function SessionExpiredModal() {
  const navigate = useNavigate();
  const signIn = () => navigate("/signin", { replace: true });

  return (
    <Modal open onClose={signIn}>
      <div role="alertdialog" aria-modal="true" aria-labelledby="session-expired">
        <h2 id="session-expired" className="text-xl font-semibold">Session Expired</h2>
        <p className="mt-2">Please sign in again to continue.</p>
        <div className="mt-6 flex justify-end">
          <button autoFocus className="button-primary" onClick={signIn}>Sign In Again</button>
        </div>
      </div>
    </Modal>
  );
}
