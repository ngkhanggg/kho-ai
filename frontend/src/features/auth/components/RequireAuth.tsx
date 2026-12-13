import { Outlet, useNavigate } from "react-router-dom";
import EmptyPage from "../../../components/EmptyPage";
import { TrafficCone } from "lucide-react";
import { useAuth } from "../AuthContext";

export default function RequireAuth() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  if (isAuthenticated === null) {
    return null;
  }

  if (!isAuthenticated) {
    return (
      <EmptyPage
        icon={<TrafficCone size={40} />}
        title="No Authorization Found."
        description="This page is not publicly available. Please sign in first."
        button_description="Sign In"
        onAction={() => navigate("/signin")}
      />
    );
  }

  return <Outlet />;
}