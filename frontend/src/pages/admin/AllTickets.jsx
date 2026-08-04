import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge, StatusBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

const STATUSES = ['', 'Open', 'In Progress', 'Resolved', 'Closed'];
const CATEGORIES = ['', 'Hardware', 'Software', 'Network', 'Access'];
const PRIORITIES = ['', 'P1', 'P2', 'P3'];

/**
 * /admin/tickets — every ticket in the system with filters + pagination.
 * Filters are kept in the URL search params so dashboard "click a KPI"
 * deep-links work (`?status=Open`, `?slaBreach=true`, etc.).
 */
export function AllTickets() {
  const [params, setParams] = useSearchParams();
  const [page, setPage] = useState(1);

  const status = params.get('status') ?? '';
  const category = params.get('category') ?? '';
  const priority = params.get('priority') ?? '';
  const slaBreach = params.get('slaBreach') === 'true';
  const unassigned = params.get('unassigned') === 'true';

  function updateFilter(key, value) {
    const next = new URLSearchParams(params);
    if (value === '' || value === false) {
      next.delete(key);
    } else {
      next.set(key, String(value));
    }
    setParams(next);
    setPage(1);
  }

  // Build query string for the API
  const query = new URLSearchParams();
  if (status) query.set('status', status);
  if (category) query.set('category', category);
  if (priority) query.set('priority', priority);
  if (slaBreach) query.set('slaBreach', 'true');
  if (unassigned) query.set('unassigned', 'true');
  query.set('page', String(page));
  query.set('limit', '20');

  const { data, error, loading } = useFetch(`/tickets?${query.toString()}`, [page]);
  const tickets = data?.data ?? [];
  const totalPages = data?.totalPages ?? 1;
  const total = data?.count ?? 0;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-6xl mx-auto p-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">All Tickets</h1>

        {/* Filter bar */}
        <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-4 flex flex-wrap gap-3 items-center mb-5">
          <FilterSelect label="Status" value={status} options={STATUSES} onChange={(v) => updateFilter('status', v)} />
          <FilterSelect label="Category" value={category} options={CATEGORIES} onChange={(v) => updateFilter('category', v)} />
          <FilterSelect label="Priority" value={priority} options={PRIORITIES} onChange={(v) => updateFilter('priority', v)} />
          <FilterCheckbox label="SLA Breached only" checked={slaBreach} onChange={(v) => updateFilter('slaBreach', v)} />
          <FilterCheckbox label="Unassigned only" checked={unassigned} onChange={(v) => updateFilter('unassigned', v)} />
        </div>

        {loading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}
        {error && <p className="text-red-600 dark:text-red-400">{error.message}</p>}

        {!loading && (
          <>
            <p className="text-xs text-slate-500 dark:text-slate-400 mb-2">{total} ticket{total === 1 ? '' : 's'} found.</p>
            <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl overflow-hidden">
              <table className="w-full">
                <thead className="bg-slate-50 dark:bg-slate-700/50 text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
                  <tr>
                    <th className="text-left p-3">Ticket</th>
                    <th className="text-left p-3">Title</th>
                    <th className="text-left p-3">Category</th>
                    <th className="text-left p-3">Priority</th>
                    <th className="text-left p-3">Status</th>
                    <th className="text-left p-3">Assigned to</th>
                  </tr>
                </thead>
                <tbody className="text-sm">
                  {tickets.map((t) => (
                    <tr key={t.ticketNumber} className="border-t border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
                      <td className="p-3">
                        <Link to={`/tickets/${t.ticketNumber}`} className="font-mono text-slate-700 dark:text-slate-300 hover:text-blue-600 dark:hover:text-blue-400">
                          {t.ticketNumber}
                        </Link>
                      </td>
                      <td className="p-3 text-slate-900 dark:text-slate-100">
                        <Link to={`/tickets/${t.ticketNumber}`} className="hover:text-blue-600 dark:hover:text-blue-400">
                          {t.title}
                        </Link>
                      </td>
                      <td className="p-3 text-slate-600 dark:text-slate-400">{t.category}</td>
                      <td className="p-3"><PriorityBadge priority={t.priority} /></td>
                      <td className="p-3">
                        <span className="inline-flex items-center gap-1.5">
                          <StatusBadge status={t.status} />
                          <SlaBadge breached={t.slaBreach} />
                        </span>
                      </td>
                      <td className="p-3 text-slate-600 dark:text-slate-400">{t.assignedTo ?? '—'}</td>
                    </tr>
                  ))}
                  {tickets.length === 0 && (
                    <tr>
                      <td colSpan={6} className="text-center p-6 text-slate-500 dark:text-slate-400">
                        No tickets match the current filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            {totalPages > 1 && (
              <div className="flex justify-center items-center gap-3 mt-4 text-sm">
                <button
                  type="button"
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page <= 1}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-40"
                >
                  ← Prev
                </button>
                <span className="text-slate-600 dark:text-slate-400">
                  Page {page} of {totalPages}
                </span>
                <button
                  type="button"
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  disabled={page >= totalPages}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-40"
                >
                  Next →
                </button>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}

function FilterSelect({ label, value, options, onChange }) {
  return (
    <label className="flex items-center gap-2 text-sm">
      <span className="text-slate-600 dark:text-slate-400">{label}:</span>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100"
      >
        {options.map((o) => (
          <option key={o} value={o}>
            {o === '' ? 'All' : o}
          </option>
        ))}
      </select>
    </label>
  );
}

function FilterCheckbox({ label, checked, onChange }) {
  return (
    <label className="flex items-center gap-1.5 text-sm text-slate-700 dark:text-slate-300">
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      {label}
    </label>
  );
}
