import { Link } from 'react-router-dom';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

/**
 * /admin/dashboard — Admin's KPIs, unassigned alerts, SLA breakdowns,
 * and the weekly summary report. Wires to GET /dashboard/admin and
 * GET /dashboard/admin/weekly-report.
 */
export function AdminDashboard() {
  const { data: kpis, loading: kLoading } = useFetch('/dashboard/admin');
  const { data: week, loading: wLoading } = useFetch('/dashboard/admin/weekly-report');

  const k = kpis?.data;
  const w = week?.data;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-6xl mx-auto p-6 space-y-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">Admin Dashboard</h1>

        {kLoading && <p className="text-slate-500 dark:text-slate-400">Loading metrics…</p>}

        {k && (
          <>
            {/* KPI cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <KpiCard label="Open Tickets" value={k.openCount} to="/admin/tickets?status=Open" color="blue" />
              <KpiCard label="In Progress" value={k.inProgressCount} to="/admin/tickets?status=In%20Progress" color="yellow" />
              <KpiCard label="Resolved Today" value={k.resolvedTodayCount} to="/admin/tickets?status=Resolved" color="green" />
              <KpiCard label="SLA Breached" value={k.slaBreachedCount} to="/admin/tickets?slaBreach=true" color="rose" />
            </div>

            {/* Unassigned over 30 min */}
            <section className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5">
              <h2 className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">
                ⚠ Unassigned more than 30 minutes
              </h2>
              {k.unassignedOver30Min.length === 0 ? (
                <p className="text-sm text-slate-500 dark:text-slate-400">All tickets are assigned. ✓</p>
              ) : (
                <ul className="space-y-2">
                  {k.unassignedOver30Min.map((t) => (
                    <li key={t.ticketNumber}>
                      <Link
                        to={`/tickets/${t.ticketNumber}`}
                        className="flex items-center justify-between gap-3 p-3 rounded-lg bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-700 hover:bg-amber-100 dark:hover:bg-amber-900/30 transition"
                      >
                        <div className="flex items-center gap-2 min-w-0">
                          <span className="font-mono text-sm text-slate-600 dark:text-slate-300">{t.ticketNumber}</span>
                          <span className="font-medium text-slate-900 dark:text-slate-100 truncate">{t.title}</span>
                          <PriorityBadge priority={t.priority} />
                        </div>
                        <span className="text-xs font-medium text-amber-700 dark:text-amber-400 whitespace-nowrap">
                          {t.minutesUnassigned} min unassigned
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            {/* SLA Breach Breakdowns */}
            <section className="grid md:grid-cols-2 gap-4">
              <BreakdownCard title="SLA Breaches by Category" data={k.slaBreachByCategory} />
              <BreakdownCard title="SLA Breaches by Priority" data={k.slaBreachByPriority} />
            </section>
          </>
        )}

        {/* Weekly Summary */}
        <section className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5">
          <h2 className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">
            Weekly Summary Report
          </h2>
          {wLoading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}
          {w && (
            <div className="space-y-3">
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Week of <strong className="text-slate-900 dark:text-slate-200">{w.weekStart}</strong> to <strong className="text-slate-900 dark:text-slate-200">{w.weekEnd}</strong>
              </p>
              <div className="grid grid-cols-3 gap-4">
                <Stat label="Total Created" value={w.totalTicketsCreated} />
                <Stat label="Resolved" value={w.totalTicketsResolved} />
                <Stat
                  label="Avg Resolution"
                  value={w.avgResolutionTimeMinutes ? `${w.avgResolutionTimeMinutes} min` : '—'}
                />
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-2 mt-3">
                  Breach by Category
                </p>
                <BreakdownInline data={w.breachCountByCategory} />
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

const COLORS = {
  blue: 'bg-blue-50 dark:bg-blue-900/30 border-blue-200 dark:border-blue-700 text-blue-700 dark:text-blue-300',
  yellow: 'bg-yellow-50 dark:bg-yellow-900/30 border-yellow-200 dark:border-yellow-700 text-yellow-800 dark:text-yellow-300',
  green: 'bg-green-50 dark:bg-green-900/30 border-green-200 dark:border-green-700 text-green-700 dark:text-green-300',
  rose: 'bg-rose-50 dark:bg-rose-900/30 border-rose-200 dark:border-rose-700 text-rose-700 dark:text-rose-300',
};

function KpiCard({ label, value, to, color }) {
  return (
    <Link
      to={to}
      className={`block rounded-2xl border p-5 transition hover:shadow-sm ${COLORS[color] ?? COLORS.blue}`}
    >
      <p className="text-3xl font-bold">{value}</p>
      <p className="text-xs font-medium mt-1 opacity-80">{label}</p>
    </Link>
  );
}

function BreakdownCard({ title, data }) {
  return (
    <div className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-2xl p-5">
      <h3 className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">{title}</h3>
      <BreakdownInline data={data} />
    </div>
  );
}

function BreakdownInline({ data }) {
  const entries = Object.entries(data);
  return (
    <ul className="flex flex-wrap gap-4">
      {entries.map(([k, v]) => (
        <li key={k} className="flex items-baseline gap-1.5">
          <span className="text-sm text-slate-500 dark:text-slate-400">{k}:</span>
          <span className="text-sm font-semibold text-slate-900 dark:text-slate-100">{v}</span>
        </li>
      ))}
    </ul>
  );
}

function Stat({ label, value }) {
  return (
    <div className="bg-slate-50 dark:bg-slate-700/50 rounded-lg p-3">
      <p className="text-xl font-bold text-slate-900 dark:text-slate-100">{value}</p>
      <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{label}</p>
    </div>
  );
}
