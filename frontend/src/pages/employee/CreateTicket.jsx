import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ApiError, apiFetch } from '../../api.js';
import { TopNav } from '../../components/TopNav.jsx';

const CATEGORIES = ['Hardware', 'Software', 'Network', 'Access'];
const PRIORITIES = ['P1', 'P2', 'P3'];

/**
 * /tickets/new — Employee-only form to raise a new ticket. On success
 * redirects back to the list and surfaces a flash message there.
 */
export function CreateTicket() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: '',
    description: '',
    category: 'Hardware',
    priority: 'P2',
    notes: '',
  });
  const [fieldErrors, setFieldErrors] = useState({});
  const [topError, setTopError] = useState(null);
  const [busy, setBusy] = useState(false);

  function update(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setFieldErrors({});
    setTopError(null);
    setBusy(true);
    try {
      const res = await apiFetch('/tickets', {
        method: 'POST',
        body: {
          ...form,
          notes: form.notes.trim() ? form.notes.trim() : undefined,
        },
      });
      const ticketNo = res.data.ticketNumber;
      navigate('/tickets', { state: { flash: `Ticket ${ticketNo} created.` } });
    } catch (err) {
      if (err instanceof ApiError && err.details?.length) {
        const next = {};
        for (const d of err.details) next[d.field] = d.message;
        setFieldErrors(next);
      } else {
        setTopError(err instanceof ApiError ? err.message : 'Failed to create ticket');
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-2xl mx-auto p-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">Create New Ticket</h1>

        <form
          onSubmit={handleSubmit}
          className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-200 dark:border-slate-700 p-6 space-y-4"
        >
          {topError && (
            <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 text-red-700 dark:text-red-300 text-sm rounded-lg p-3">
              {topError}
            </div>
          )}

          <TextField
            label="Title"
            value={form.title}
            onChange={(v) => update('title', v)}
            error={fieldErrors.title}
            required
            maxLength={200}
          />

          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Description</label>
            <textarea
              required
              maxLength={2000}
              rows={4}
              value={form.description}
              onChange={(e) => update('description', e.target.value)}
              className={`w-full px-4 py-2.5 rounded-lg border ${
                fieldErrors.description ? 'border-red-400' : 'border-slate-300 dark:border-slate-600'
              } bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition`}
            />
            {fieldErrors.description && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{fieldErrors.description}</p>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <SelectField
              label="Category"
              value={form.category}
              onChange={(v) => update('category', v)}
              options={CATEGORIES}
            />
            <SelectField
              label="Priority"
              value={form.priority}
              onChange={(v) => update('priority', v)}
              options={PRIORITIES}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
              Additional Notes <span className="text-slate-400 dark:text-slate-500 font-normal">(optional)</span>
            </label>
            <textarea
              rows={2}
              maxLength={500}
              value={form.notes}
              onChange={(e) => update('notes', e.target.value)}
              className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => navigate('/tickets')}
              className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-100"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={busy}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
            >
              {busy ? 'Submitting…' : 'Submit Ticket'}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}

function TextField({ label, value, onChange, error, maxLength, required }) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">{label}</label>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        maxLength={maxLength}
        className={`w-full px-4 py-2.5 rounded-lg border ${
          error ? 'border-red-400' : 'border-slate-300 dark:border-slate-600'
        } bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition`}
      />
      {error && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{error}</p>}
    </div>
  );
}

function SelectField({ label, value, onChange, options }) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">{label}</label>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
      >
        {options.map((o) => (
          <option key={o} value={o}>
            {o}
          </option>
        ))}
      </select>
    </div>
  );
}
