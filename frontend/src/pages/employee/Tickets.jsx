import { useState } from 'react';
import { Link } from 'react-router-dom';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge, StatusBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

const FILTERS = ['All', 'Open', 'In Progress', 'Resolved', 'Closed'];

/**
 * /tickets — the employee's own ticket list with a status filter.
 * Wires to GET /tickets (role-filtered server-side).
 */
export function EmployeeTickets() {
  const [filter, setFilter] = useState('All');
  const path = filter === 'All' ? '/tickets' : `/tickets?status=${encodeURIComponent(filter)}`;
  const { data, error, loading } = useFetch(path, [filter]);

  const tickets = data?.data ?? [];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-5xl mx-auto p-6">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">My Tickets</h1>
          <Link
            to="/tickets/new"
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg transition"
          >
            + Create Ticket
          </Link>
        </div>

        <div className="flex flex-wrap gap-2 mb-5">
          {FILTERS.map((f) => (
            <button
              key={f}
              type="button"
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 text-sm font-medium rounded-full transition ${
                filter === f
                  ? 'bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900'
                  : 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600'
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        {loading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}
        {error && <p className="text-red-600 dark:text-red-400">{error.message}</p>}

        {!loading && tickets.length === 0 && (
          <div className="bg-white dark:bg-slate-800 border border-dashed border-slate-300 dark:border-slate-700 rounded-xl p-10 text-center text-slate-500 dark:text-slate-400">
            You haven't raised any tickets yet. Click "Create Ticket" to get started.
          </div>
        )}

        <ul className="space-y-3">
          {tickets.map((t) => (
            <li key={t.ticketNumber}>
              <Link
                to={`/tickets/${t.ticketNumber}`}
                className="block bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-5 hover:border-blue-400 dark:hover:border-blue-500 hover:shadow-sm transition"
              >
                <div className="flex items-center justify-between mb-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm text-slate-500 dark:text-slate-400">{t.ticketNumber}</span>
                    <span className="font-semibold text-slate-900 dark:text-slate-100">{t.title}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <PriorityBadge priority={t.priority} />
                    <StatusBadge status={t.status} />
                    <SlaBadge breached={t.slaBreach} />
                  </div>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  {t.category} • Created {new Date(t.createdAt).toLocaleString()} •{' '}
                  {t.assignedTo ? `Assigned to ${t.assignedTo}` : 'Assignment: pending'}
                </p>
              </Link>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
