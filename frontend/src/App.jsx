import { Navigate, Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from './components/ProtectedRoute.jsx';
import { getUser, landingFor } from './auth.js';
import { Login } from './pages/Login.jsx';
import { Register } from './pages/Register.jsx';
import { Profile } from './pages/Profile.jsx';
import { TicketDetailDispatcher } from './pages/TicketDetailDispatcher.jsx';
import { EmployeeTickets } from './pages/employee/Tickets.jsx';
import { CreateTicket } from './pages/employee/CreateTicket.jsx';
import { AgentQueue } from './pages/agent/Queue.jsx';
import { Unassigned } from './pages/agent/Unassigned.jsx';
import { AdminDashboard } from './pages/admin/Dashboard.jsx';
import { AllTickets } from './pages/admin/AllTickets.jsx';

/**
 * Route table. Mirrors docs/UI_FLOW.md §7 "Complete Page Inventory".
 *
 * Note on `/tickets/:id`: same URL renders three different components
 * depending on the caller's role — the dispatcher handles that.
 */
export function App() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* Any authenticated role */}
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <Profile />
          </ProtectedRoute>
        }
      />
      <Route
        path="/tickets/:id"
        element={
          <ProtectedRoute>
            <TicketDetailDispatcher />
          </ProtectedRoute>
        }
      />

      {/* Employee */}
      <Route
        path="/tickets"
        element={
          <ProtectedRoute roles={['Employee']}>
            <EmployeeTickets />
          </ProtectedRoute>
        }
      />
      <Route
        path="/tickets/new"
        element={
          <ProtectedRoute roles={['Employee']}>
            <CreateTicket />
          </ProtectedRoute>
        }
      />

      {/* IT Agent */}
      <Route
        path="/agent/queue"
        element={
          <ProtectedRoute roles={['IT Agent']}>
            <AgentQueue />
          </ProtectedRoute>
        }
      />
      <Route
        path="/agent/unassigned"
        element={
          <ProtectedRoute roles={['IT Agent']}>
            <Unassigned />
          </ProtectedRoute>
        }
      />

      {/* IT Admin */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute roles={['IT Admin']}>
            <AdminDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/tickets"
        element={
          <ProtectedRoute roles={['IT Admin']}>
            <AllTickets />
          </ProtectedRoute>
        }
      />

      {/* Root: send users to their role-specific landing or to login. */}
      <Route path="/" element={<RootRedirect />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function RootRedirect() {
  const user = getUser();
  return <Navigate to={user ? landingFor(user.role) : '/login'} replace />;
}
