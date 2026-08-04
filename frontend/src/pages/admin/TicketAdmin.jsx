import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ApiError, apiFetch } from '../../api.js';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge, StatusBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

/**
 * /tickets/:id rendered for an IT Admin — full read-only payload plus
 * three controls: assign to any agent, view full audit trail, delete.
 */
export function AdminTicketDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data, error, loading, reload } = useFetch(`/tickets/${id}`);
  const { data: auditData } = useFetch(`/tickets/${id}/audit-trail`);

  if (loading) return <Shell><p className="text-slate-500 dark:text-slate-400">Loading…</p></Shell>;
  if (error) return <Shell><p className="text-red-600 dark:text-red-400">{error.message}</p></Shell>;
  const t = data?.data;
  if (!t) return null;
  const audit = auditData?.data ?? [];

  return (
    <Shell>
      <Link to="/admin/tickets" className="text-sm text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
        ← Back to All Tickets
      </Link>

      <header className="mt-3 flex items-start justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">
            <span className="font-mono text-base text-slate-500 dark:text-slate-400 mr-2">{t.ticketNumber}</span>
            {t.title}
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            {t.category} • Raised by {t.createdBy.name} ({t.createdBy.employeeId}) •
            Created {new Date(t.createdAt).toLocaleString()}
          </p>
        </div>
        <div className="flex items-center gap-1.5">
          <PriorityBadge priority={t.priority} />
          <StatusBadge status={t.status} />
          <SlaBadge breached={t.slaBreach} />
        </div>
      </header>

      <Section title="Description">
        <p className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{t.description}</p>
      </Section>

      {t.notes && (
        <Section title="Notes">
          <p className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{t.notes}</p>
        </Section>
      )}

      <Section title="Assignment">
        <p className="text-sm text-slate-600 dark:text-slate-400 mb-3">
          Currently:{' '}
          <strong className="text-slate-900 dark:text-slate-100">{t.assignedTo ?? <em className="font-normal text-slate-500 dark:text-slate-400">Unassigned</em>}</strong>
        </p>
        <AssignControl ticketNo={t.ticketNumber} currentAssignee={t.assignedTo} onAssigned={reload} />
      </Section>

      {t.resolutionNote && (
        <Section title="Resolution">
          <p className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{t.resolutionNote}</p>
          {t.resolvedAt && (
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-2">Resolved {new Date(t.resolvedAt).toLocaleString()}</p>
          )}
        </Section>
      )}

      <Section title="Comments">
        {t.comments?.length ? (
          <ul className="space-y-3">
            {t.comments.map((c) => (
              <li key={c.commentId} className="bg-slate-50 dark:bg-slate-700/50 rounded-lg p-3">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium text-slate-900 dark:text-slate-100">{c.author.name}</span>
                  <span className="text-xs text-slate-500 dark:text-slate-400">{new Date(c.createdAt).toLocaleString()}</span>
                </div>
                <p className="text-slate-700 dark:text-slate-300 text-sm whitespace-pre-wrap">{c.text}</p>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-slate-500 dark:text-slate-400 text-sm">No comments yet.</p>
        )}
      </Section>

      <Section title="Audit Trail">
        {audit.length === 0 ? (
          <p className="text-slate-500 dark:text-slate-400 text-sm">No audit entries yet.</p>
        ) : (
          <ul className="space-y-1.5 text-sm">
            {audit.map((a, i) => (
              <li key={i} className="flex items-center gap-2 flex-wrap">
                <span className="text-slate-500 dark:text-slate-400">{new Date(a.at).toLocaleString()}</span>
                <span>—</span>
                <span className="font-mono text-xs text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-700 px-1.5 py-0.5 rounded">
                  {a.action}
                </span>
                <span className="text-slate-700 dark:text-slate-300">{describeAudit(a)}</span>
                <span className="text-xs text-slate-400 dark:text-slate-500">by {a.actor.name}</span>
              </li>
            ))}
          </ul>
        )}
      </Section>

      <section className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-700 rounded-xl p-5 mt-4">
        <h2 className="text-xs font-semibold text-red-700 dark:text-red-400 uppercase tracking-wider mb-2">Danger zone</h2>
        <DeleteButton ticketNo={t.ticketNumber} onDeleted={() => navigate('/admin/tickets')} />
      </section>
    </Shell>
  );
}

function describeAudit(a) {
  switch (a.action) {
    case 'CREATE':
      return 'created ticket';
    case 'ASSIGN':
      return `assigned to ${a.toValue}`;
    case 'REASSIGN':
      return `reassigned from ${a.fromValue} to ${a.toValue}${a.reason ? ` — "${a.reason}"` : ''}`;
    case 'STATUS_CHANGE':
      return `${a.fromValue} → ${a.toValue}`;
    case 'REOPEN':
      return `reopened${a.reason ? ` — "${a.reason}"` : ''}`;
    case 'DELETE':
      return `deleted (${a.fromValue})`;
    default:
      return '';
  }
}

function Shell({ children }) {
  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-3xl mx-auto p-6 space-y-1">{children}</main>
    </div>
  );
}

function Section({ title, children }) {
  return (
    <section className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl p-5 mt-4">
      <h2 className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">{title}</h2>
      {children}
    </section>
  );
}

function AssignControl({ ticketNo, currentAssignee, onAssigned }) {
  const { data: agentsData, loading } = useFetch('/users/agents');
  const agents = agentsData?.data ?? [];
  const [target, setTarget] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/assign`, {
        method: 'PATCH',
        body: { assignTo: target },
      });
      setTarget('');
      onAssigned();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to assign');
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <p className="text-sm text-slate-500 dark:text-slate-400">Loading agents…</p>;

  return (
    <form onSubmit={submit} className="flex flex-wrap items-center gap-2">
      <select
        value={target}
        onChange={(e) => setTarget(e.target.value)}
        required
        className="px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-rose-500 transition"
      >
        <option value="">Select an agent…</option>
        {agents
          .filter((a) => a.employeeId !== currentAssignee)
          .map((a) => (
            <option key={a.employeeId} value={a.employeeId}>
              {a.name} ({a.employeeId})
            </option>
          ))}
      </select>
      <button
        type="submit"
        disabled={busy || !target}
        className="px-4 py-2 bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
      >
        {busy ? 'Assigning…' : currentAssignee ? 'Reassign' : 'Assign'}
      </button>
      {err && <p className="text-xs text-red-600 dark:text-red-400 w-full">{err}</p>
      }
    </form>
  );
}

function DeleteButton({ ticketNo, onDeleted }) {
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function confirmDelete() {
    if (!window.confirm(`Permanently delete ${ticketNo}? This cannot be undone.`)) return;
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}`, { method: 'DELETE' });
      onDeleted();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to delete ticket');
      setBusy(false);
    }
  }

  return (
    <>
      <button
        type="button"
        onClick={confirmDelete}
        disabled={busy}
        className="px-4 py-2 bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
      >
        {busy ? 'Deleting…' : '🗑 Delete Ticket'}
      </button>
      {err && <p className="text-xs text-red-600 dark:text-red-400 mt-2">{err}</p>}
    </>
  );
}
