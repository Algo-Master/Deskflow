import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ApiError, apiFetch } from '../../api.js';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge, StatusBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';
import { getUser } from '../../auth.js';

/**
 * /tickets/:id rendered for an IT Agent — same fields as Employee view
 * plus the lifecycle action buttons (Start Working / Mark Resolved /
 * Reassign) when this agent is the current assignee.
 */
export function AgentTicketWork() {
  const { id } = useParams();
  const me = getUser();
  const { data, error, loading, reload } = useFetch(`/tickets/${id}`);

  if (loading) return <Shell><p className="text-slate-500 dark:text-slate-400">Loading…</p></Shell>;
  if (error) return <Shell><p className="text-red-600 dark:text-red-400">{error.message}</p></Shell>;
  const t = data?.data;
  if (!t) return null;

  const isMyTicket = t.assignedTo === me?.employeeId;

  return (
    <Shell>
      <Link to="/agent/queue" className="text-sm text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
        ← Back to My Queue
      </Link>

      <header className="mt-3 flex items-start justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">
            <span className="font-mono text-base text-slate-500 dark:text-slate-400 mr-2">{t.ticketNumber}</span>
            {t.title}
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            {t.category} • Raised by {t.createdBy.name} • Created {new Date(t.createdAt).toLocaleString()}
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
        <Section title="Notes from requestor">
          <p className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{t.notes}</p>
        </Section>
      )}

      <Section title="Status timeline">
        <ul className="space-y-1.5 text-sm">
          {t.statusHistory?.map((h, i) => (
            <li key={i} className="flex items-center gap-2">
              <span className="text-slate-500 dark:text-slate-400">{new Date(h.changedAt).toLocaleString()}</span>
              <span>—</span>
              <span className="font-medium text-slate-700 dark:text-slate-300">
                {h.fromStatus ? `${h.fromStatus} → ${h.toStatus}` : `Created (${h.toStatus})`}
              </span>
              <span className="text-xs text-slate-400 dark:text-slate-500">by {h.changedBy}</span>
            </li>
          ))}
        </ul>
      </Section>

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

      {isMyTicket ? (
        <Section title="Actions">
          <Actions ticket={t} onUpdated={reload} myEmployeeId={me?.employeeId} />
        </Section>
      ) : (
        <Section title="Actions">
          <p className="text-sm text-slate-500 dark:text-slate-400">
            This ticket is {t.assignedTo ? `assigned to ${t.assignedTo}` : 'unassigned'}; only the
            assigned agent can update its status.
          </p>
        </Section>
      )}
    </Shell>
  );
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

function Actions({ ticket, onUpdated, myEmployeeId }) {
  const [openForm, setOpenForm] = useState(null); // 'resolve' | 'reassign' | null

  async function startWorking() {
    await apiFetch(`/tickets/${ticket.ticketNumber}/status`, {
      method: 'PATCH',
      body: { status: 'In Progress' },
    });
    onUpdated();
  }

  return (
    <div className="space-y-3">
      {ticket.status === 'Open' && (
        <button
          type="button"
          onClick={startWorking}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg transition"
        >
          Start Working
        </button>
      )}

      {ticket.status === 'In Progress' && (
        <>
          {openForm === null && (
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => setOpenForm('resolve')}
                className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-sm font-medium rounded-lg transition"
              >
                Mark as Resolved
              </button>
              <button
                type="button"
                onClick={() => setOpenForm('reassign')}
                className="px-4 py-2 bg-slate-700 hover:bg-slate-800 text-white text-sm font-medium rounded-lg transition"
              >
                Reassign Ticket
              </button>
            </div>
          )}
          {openForm === 'resolve' && (
            <ResolveForm
              ticketNo={ticket.ticketNumber}
              onCancel={() => setOpenForm(null)}
              onDone={() => {
                setOpenForm(null);
                onUpdated();
              }}
            />
          )}
          {openForm === 'reassign' && (
            <ReassignForm
              ticketNo={ticket.ticketNumber}
              myId={myEmployeeId}
              onCancel={() => setOpenForm(null)}
              onDone={() => {
                setOpenForm(null);
                onUpdated();
              }}
            />
          )}
        </>
      )}

      {ticket.status === 'Resolved' && (
        <p className="text-sm text-slate-500 dark:text-slate-400">Awaiting auto-close or employee reopen.</p>
      )}
      {ticket.status === 'Closed' && (
        <p className="text-sm text-slate-500 dark:text-slate-400">This ticket is closed.</p>
      )}
    </div>
  );
}

function ResolveForm({ ticketNo, onCancel, onDone }) {
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/status`, {
        method: 'PATCH',
        body: { status: 'Resolved', resolutionNote: note },
      });
      onDone();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to resolve');
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="border border-green-200 dark:border-green-700 rounded-xl p-4 space-y-2">
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">Resolution note</label>
      <textarea
        value={note}
        onChange={(e) => setNote(e.target.value)}
        required
        rows={3}
        maxLength={2000}
        className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-green-500 transition"
      />
      {err && <p className="text-xs text-red-600 dark:text-red-400">{err}</p>}
      <div className="flex justify-end gap-2">
        <button type="button" onClick={onCancel} className="px-3 py-1.5 text-sm text-slate-600 dark:text-slate-400">
          Cancel
        </button>
        <button
          type="submit"
          disabled={busy || !note.trim()}
          className="px-4 py-1.5 bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
        >
          {busy ? 'Resolving…' : 'Confirm Resolve'}
        </button>
      </div>
    </form>
  );
}

function ReassignForm({ ticketNo, myId, onCancel, onDone }) {
  const { data: agentsData } = useFetch('/users/agents');
  const agents = (agentsData?.data ?? []).filter((a) => a.employeeId !== myId);

  const [target, setTarget] = useState('');
  const [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/reassign`, {
        method: 'PATCH',
        body: { assignTo: target, comment },
      });
      onDone();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to reassign');
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="border border-slate-200 dark:border-slate-700 rounded-xl p-4 space-y-3">
      <div>
        <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Reassign to</label>
        <select
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          required
          className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-slate-500 transition"
        >
          <option value="">Select an agent…</option>
          {agents.map((a) => (
            <option key={a.employeeId} value={a.employeeId}>
              {a.name} ({a.employeeId})
            </option>
          ))}
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Reason (required)</label>
        <textarea
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          required
          rows={2}
          maxLength={500}
          className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-slate-500 transition"
        />
      </div>
      {err && <p className="text-xs text-red-600 dark:text-red-400">{err}</p>}
      <div className="flex justify-end gap-2">
        <button type="button" onClick={onCancel} className="px-3 py-1.5 text-sm text-slate-600 dark:text-slate-400">
          Cancel
        </button>
        <button
          type="submit"
          disabled={busy || !target || !comment.trim()}
          className="px-4 py-1.5 bg-slate-700 hover:bg-slate-800 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
        >
          {busy ? 'Reassigning…' : 'Confirm Reassign'}
        </button>
      </div>
    </form>
  );
}
