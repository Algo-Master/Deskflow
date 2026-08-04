import { Link } from 'react-router-dom';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

/**
 * /agent/queue — the agent's own assigned tickets, grouped by status.
 * Reads GET /dashboard/agent.
 */
export function AgentQueue() {
  const { data, error, loading } = useFetch('/dashboard/agent');
  const d = data?.data ?? { open: [], inProgress: [], resolved: [] };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-5xl mx-auto p-6 space-y-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">My Assigned Tickets</h1>

        {loading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}
        {error && <p className="text-red-600 dark:text-red-400">{error.message}</p>}

        <Group title="Open" tickets={d.open} />
        <Group title="In Progress" tickets={d.inProgress} />
        <Group title="Resolved" tickets={d.resolved} />
      </main>
    </div>
  );
}

function Group({ title, tickets }) {
  return (
    <section>
      <h2 className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">
        {title} ({tickets.length})
      </h2>
      {tickets.length === 0 ? (
        <p className="text-sm text-slate-500 dark:text-slate-400">No {title.toLowerCase()} tickets.</p>
      ) : (
        <ul className="space-y-2">
          {tickets.map((t) => (
            <li key={t.ticketNumber}>
              <Link
                to={`/tickets/${t.ticketNumber}`}
                className="block bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-4 hover:border-purple-400 dark:hover:border-purple-500 hover:shadow-sm transition"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm text-slate-500 dark:text-slate-400">{t.ticketNumber}</span>
                    <span className="font-semibold text-slate-900 dark:text-slate-100">{t.title}</span>
                  </div>
                  <PriorityBadge priority={t.priority} />
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                  Created {new Date(t.createdAt).toLocaleString()}
                </p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
