import { Navigate } from 'react-router-dom';
import { getUser } from '../auth.js';
import { EmployeeTicketDetail } from './employee/TicketDetail.jsx';
import { AgentTicketWork } from './agent/TicketWork.jsx';
import { AdminTicketDetail } from './admin/TicketAdmin.jsx';

/**
 * /tickets/:id renders one of three views depending on the caller's role
 * (docs/UI_FLOW.md §1: "same URL, context-aware content and actions").
 */
export function TicketDetailDispatcher() {
  const user = getUser();
  if (!user) return <Navigate to="/login" replace />;
  if (user.role === 'Employee') return <EmployeeTicketDetail />;
  if (user.role === 'IT Agent') return <AgentTicketWork />;
  if (user.role === 'IT Admin') return <AdminTicketDetail />;
  return <Navigate to="/login" replace />;
}
