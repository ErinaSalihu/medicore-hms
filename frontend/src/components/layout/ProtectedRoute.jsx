import { Navigate, useLocation } from "react-router-dom";
import { useAuthStore } from "../../store/authStore.js";

export function ProtectedRoute({ children, roles }) {
  const accessToken = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const location = useLocation();

  if (!accessToken) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (roles?.length && user) {
    const names = new Set(user.roles?.map((r) => r.name.toLowerCase()) || []);
    const allowed = roles.some((r) => names.has(r.toLowerCase())) || names.has("admin");
    if (!allowed) {
      return <Navigate to="/" replace />;
    }
  }

  return children;
}
