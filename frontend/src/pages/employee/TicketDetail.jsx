import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ApiError, apiFetch } from '../../api.js';
import { TopNav } from '../../components/TopNav.jsx';
import { PriorityBadge, SlaBadge, StatusBadge } from '../../components/StatusBadge.jsx';
import { useFetch } from '../../hooks/useFetch.js';

const REOPEN_WINDOW_HOURS = 24;

/**
 * /tickets/:id rendered for an Employee — read-only detail plus three
 * action panels (add comment, reopen, delete) that show conditionally
 * based on status and the 24h reopen window.
 */
export function EmployeeTicketDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data, error, loading, reload } = useFetch(`/tickets/${id}`);

  if (loading) return <Shell><p className="text-slate-500 dark:text-slate-400">Loading…</p></Shell>;
  if (error) return <Shell><p className="text-red-600 dark:text-red-400">{error.message}</p></Shell>;
  const t = data?.data;
  if (!t) return null;

  const isOpen = t.status === 'Open';
  const isResolved = t.status === 'Resolved';
  const withinReopenWindow =
    isResolved &&
    t.resolvedAt &&
    Date.now() - new Date(t.resolvedAt).getTime() <
      REOPEN_WINDOW_HOURS * 60 * 60 * 1000;
  const canDelete = isOpen || t.status === 'Closed';

  return (
    <Shell>
      <Link to="/tickets" className="text-sm text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
        ← Back to My Tickets
      </Link>

      <header className="mt-3 flex items-start justify-between gap-3 flex-wrap">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">
            <span className="font-mono text-base text-slate-500 dark:text-slate-400 mr-2">{t.ticketNumber}</span>
            {t.title}
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            {t.category} • Created {new Date(t.createdAt).toLocaleString()}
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

      <Section title="Assigned to">
        <p className="text-slate-700 dark:text-slate-300">{t.assignedTo ?? <em className="text-slate-500 dark:text-slate-400">Pending assignment</em>}</p>
      </Section>

      {t.resolutionNote && (
        <Section title="Resolution">
          <p className="whitespace-pre-wrap text-slate-700 dark:text-slate-300">{t.resolutionNote}</p>
          {t.resolvedAt && (
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-2">
              Resolved {new Date(t.resolvedAt).toLocaleString()}
            </p>
          )}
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
        {isOpen && <AddCommentForm ticketNo={t.ticketNumber} onAdded={reload} />}
      </Section>

      <div className="flex gap-2 mt-6">
        {withinReopenWindow && <ReopenButton ticketNo={t.ticketNumber} onDone={reload} />}
        {canDelete && (
          <DeleteButton ticketNo={t.ticketNumber} onDeleted={() => navigate('/tickets')} />
        )}
      </div>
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

function AddCommentForm({ ticketNo, onAdded }) {
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/comments`, { method: 'POST', body: { text } });
      setText('');
      onAdded();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to add comment');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-4 space-y-2">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        required
        rows={2}
        maxLength={1000}
        placeholder="Add a comment…"
        className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
      />
      {err && <p className="text-xs text-red-600 dark:text-red-400">{err}</p>}
      <div className="flex justify-end">
        <button
          type="submit"
          disabled={busy || !text.trim()}
          className="px-4 py-1.5 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
        >
          {busy ? 'Adding…' : 'Add Comment'}
        </button>
      </div>
    </form>
  );
}

function ReopenButton({ ticketNo, onDone }) {
  const [reason, setReason] = useState('');
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  async function confirm() {
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(`/tickets/${ticketNo}/reopen`, { method: 'POST', body: { reason } });
      onDone();
      setOpen(false);
      setReason('');
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : 'Failed to reopen ticket');
    } finally {
      setBusy(false);
    }
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white text-sm font-medium rounded-lg transition"
      >
        Reopen Ticket
      </button>
    );
  }
  return (
    <div className="w-full bg-white dark:bg-slate-800 border border-amber-200 dark:border-amber-700 rounded-xl p-4 space-y-2">
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300">Reason for reopening</label>
      <textarea
        value={reason}
        onChange={(e) => setReason(e.target.value)}
        rows={2}
        required
        className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-amber-500 transition"
      />
      {err && <p className="text-xs text-red-600 dark:text-red-400">{err}</p>}
      <div className="flex justify-end gap-2">
        <button type="button" onClick={() => setOpen(false)} className="px-3 py-1.5 text-sm text-slate-600 dark:text-slate-400">
          Cancel
        </button>
        <button
          type="button"
          onClick={confirm}
          disabled={busy || !reason.trim()}
          className="px-4 py-1.5 bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
        >
          {busy ? 'Reopening…' : 'Confirm Reopen'}
        </button>
      </div>
    </div>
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
        {busy ? 'Deleting…' : 'Delete Ticket'}
      </button>
      {err && <p className="text-xs text-red-600 dark:text-red-400 ml-2">{err}</p>}
    </>
  );
}
