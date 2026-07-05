import { Navigate, Outlet } from 'react-router-dom';

/**
 * Route guard scaffold for Phase 2 authentication.
 *
 * Currently a pass-through so routing structure is stable before auth lands.
 * Replace the body with a real session/workspace check when auth ships.
 */
export function ProtectedRoute() {
  const isAuthenticated = true;

  if (!isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}
