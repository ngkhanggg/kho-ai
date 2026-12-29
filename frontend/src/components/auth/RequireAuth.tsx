import { TrafficCone } from "lucide-react";
import { Link, Outlet } from "react-router-dom";
import { useAuth } from "@/components/auth/AuthContext";
import SessionExpiredModal from "@/components/modals/SessionExpiredModal";
import EmptyPage from "@/components/ui/EmptyPage";

export default function RequireAuth() {
  const { session } = useAuth();
  if (session === "expired") return <SessionExpiredModal />;
  if (session === "unavailable") {
    return (
      <EmptyPage
        icon={<TrafficCone size={40} />}
        title="Couldn’t check your session"
        description="Check your connection and try again."
        action={<button className="button-primary" onClick={() => window.location.reload()}>Retry</button>}
      />
    );
  }
  if (!session) {
    return (
      <EmptyPage
        icon={<TrafficCone size={40} />}
        title="No Authorization Found."
        description="Please sign in to access this page."
        action={<Link className="button-primary" to="/signin">Sign In</Link>}
      />
    );
  }
  return <Outlet />;
}
