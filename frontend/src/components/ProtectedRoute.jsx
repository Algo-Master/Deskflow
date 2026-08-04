import { Navigate, useLocation } from 'react-router-dom';
import { getUser, landingFor } from '../auth.js';

/**
 * Gate a route on authentication and (optionally) role.
 *
 *   <ProtectedRoute>             ...any authed user
 *   <ProtectedRoute roles={['Employee']}>     ...only Employees
 *
 * - Not logged in       -> redirect to /login
 * - Wrong role          -> redirect to that role's home page (per UI_FLOW)
 * - Allowed             -> render children
 */
export function ProtectedRoute({ children, roles }) {
  const user = getUser();
  const location = useLocation();

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (roles && !roles.includes(user.role)) {
    return <Navigate to={landingFor(user.role)} replace />;
  }

  return children;
}
