import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ApiError, apiFetch } from '../../api.js';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

/**
 * /agent/unassigned — pool of tickets waiting for an agent. Each row
 * has an [Assign to Me] button wired to PATCH /tickets/:id/assign.
 */
export function Unassigned() {
  const { data, error, loading, reload } = useFetch('/tickets?unassigned=true');
  const [claimingId, setClaimingId] = useState(null);
  const [errMsg, setErrMsg] = useState(null);

  const tickets = data?.data ?? [];

  async function claim(ticketNo) {
    setClaimingId(ticketNo);
    setErrMsg(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/assign`, { method: 'PATCH', body: {} });
      reload();
    } catch (e) {
      setErrMsg(e instanceof ApiError ? e.message : 'Failed to claim ticket');
    } finally {
      setClaimingId(null);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-5xl mx-auto p-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-6">Unassigned Tickets</h1>

        {loading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}
        {error && <p className="text-red-600 dark:text-red-400">{error.message}</p>}
        {errMsg && (
          <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 text-red-700 dark:text-red-300 text-sm rounded-lg p-3 mb-3">
            {errMsg}
          </div>
        )}

        {!loading && tickets.length === 0 && (
          <div className="bg-white dark:bg-slate-800 border border-dashed border-slate-300 dark:border-slate-700 rounded-xl p-10 text-center text-slate-500 dark:text-slate-400">
            No unassigned tickets — great work, team!
          </div>
        )}

        <ul className="space-y-3">
          {tickets.map((t) => (
            <li
              key={t.ticketNumber}
              className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-5 flex items-center justify-between gap-4"
            >
              <Link to={`/tickets/${t.ticketNumber}`} className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-mono text-sm text-slate-500 dark:text-slate-400">{t.ticketNumber}</span>
                  <span className="font-semibold text-slate-900 dark:text-slate-100">{t.title}</span>
                </div>
                <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
                  <span>{t.category}</span>
                  <PriorityBadge priority={t.priority} />
                  <SlaBadge breached={t.slaBreach} />
                  <span>• Created {new Date(t.createdAt).toLocaleString()}</span>
                </div>
              </Link>
              <button
                type="button"
                onClick={() => claim(t.ticketNumber)}
                disabled={claimingId === t.ticketNumber}
                className="px-4 py-2 bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg whitespace-nowrap transition"
              >
                {claimingId === t.ticketNumber ? 'Claiming…' : 'Assign to Me'}
              </button>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
