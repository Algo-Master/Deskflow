import { Link, NavLink, useNavigate } from 'react-router-dom';
import { getUser, landingFor, logout } from '../auth.js';
import { TicketIcon } from './icons.jsx';
import { ThemeToggle } from './ThemeToggle.jsx';

/** Per-role pill colours match the wireframes (admin = rose, agent = purple, employee = blue). */
const ROLE_PILL = {
  Employee: 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300',
  'IT Agent': 'bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300',
  'IT Admin': 'bg-rose-100 text-rose-700 dark:bg-rose-900/40 dark:text-rose-300',
};

/**
 * Authenticated top nav. Renders different links per role
 * (see docs/UI_FLOW.md §6 — Top Navigation Bar).
 */
export function TopNav() {
  const user = getUser();
  const navigate = useNavigate();

  if (!user) return null;

  function handleLogout() {
    logout();
    navigate('/login', { replace: true });
  }

  return (
    <header className="bg-white dark:bg-slate-800 border-b border-slate-200 dark:border-slate-700">
      <div className="max-w-6xl mx-auto px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Link
            to={landingFor(user.role)}
            className="flex items-center gap-2 text-slate-900 dark:text-slate-100 hover:opacity-80"
          >
            <div className="w-9 h-9 bg-blue-600 rounded-xl flex items-center justify-center text-white">
              <TicketIcon className="w-6 h-6" />
            </div>
            <span className="font-bold">DeskFlow</span>
          </Link>
          <span
            className={`hidden sm:inline-flex ml-1 px-2 py-0.5 text-xs font-medium rounded-full ${
              ROLE_PILL[user.role] ?? 'bg-slate-100 text-slate-700 dark:bg-slate-700 dark:text-slate-300'
            }`}
          >
            {user.role}
          </span>
        </div>

        <nav className="flex items-center gap-1 text-sm">
          {user.role === 'Employee' && <NavItem to="/tickets">My Tickets</NavItem>}
          {user.role === 'IT Agent' && (
            <>
              <NavItem to="/agent/queue">My Queue</NavItem>
              <NavItem to="/agent/unassigned">Unassigned</NavItem>
            </>
          )}
          {user.role === 'IT Admin' && (
            <>
              <NavItem to="/admin/dashboard">Dashboard</NavItem>
              <NavItem to="/admin/tickets">All Tickets</NavItem>
            </>
          )}
          <NavItem to="/profile">Profile</NavItem>
          <button
            type="button"
            onClick={handleLogout}
            className="ml-2 px-3 py-1.5 rounded-md text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-700 dark:hover:text-slate-100 transition"
          >
            Logout
          </button>
          <ThemeToggle />
        </nav>
      </div>
    </header>
  );
}

function NavItem({ to, children }) {
  return (
    <NavLink
      to={to}
      end
      className={({ isActive }) =>
        `px-3 py-1.5 rounded-md transition ${
          isActive
            ? 'bg-blue-50 text-blue-700 font-medium dark:bg-blue-900/40 dark:text-blue-300'
            : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-700 dark:hover:text-slate-100'
        }`
      }
    >
      {children}
    </NavLink>
  );
}
