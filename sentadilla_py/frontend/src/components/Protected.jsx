import { Navigate } from "react-router-dom";

export function Protected({ user, children }) {
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

export function AdminOnly({ user, children }) {
  if (!user || user.role !== "ADMIN") return <Navigate to="/" replace />;
  return children;
}
