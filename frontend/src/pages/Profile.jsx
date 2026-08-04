import { useEffect, useState } from 'react';
import { ApiError, apiFetch } from '../api.js';
import { TopNav } from '../components/TopNav.jsx';
import { useFetch } from '../hooks/useFetch.js';

/**
 * /profile — view and edit the authenticated user's profile.
 * employeeId and role are immutable; name / email / mobile are editable
 * (BRD FR-03).
 */
export function Profile() {
  const { data, loading, reload } = useFetch('/users/me');
  const [form, setForm] = useState({ name: '', email: '', mobile: '' });
  const [error, setError] = useState(null);
  const [flash, setFlash] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (data?.data) {
      setForm({
        name: data.data.name,
        email: data.data.email,
        mobile: data.data.mobile,
      });
    }
  }, [data]);

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    setFlash(null);
    try {
      await apiFetch('/users/me', { method: 'PATCH', body: form });
      setFlash('Profile updated successfully.');
      reload();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Update failed');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <TopNav />
      <main className="max-w-2xl mx-auto p-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 mb-4">My Profile</h1>

        {loading && <p className="text-slate-500 dark:text-slate-400">Loading…</p>}

        {data?.data && (
          <form
            onSubmit={handleSubmit}
            className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-200 dark:border-slate-700 p-6 space-y-4"
          >
            {error && (
              <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 text-red-700 dark:text-red-300 text-sm rounded-lg p-3">
                {error}
              </div>
            )}
            {flash && (
              <div className="bg-green-50 dark:bg-green-900/30 border border-green-200 dark:border-green-700 text-green-700 dark:text-green-300 text-sm rounded-lg p-3">
                {flash}
              </div>
            )}

            <ReadOnly label="Employee ID" value={data.data.employeeId} />
            <ReadOnly label="Role" value={data.data.role} />

            <Editable
              label="Name"
              value={form.name}
              onChange={(v) => setForm((f) => ({ ...f, name: v }))}
            />
            <Editable
              label="Email"
              type="email"
              value={form.email}
              onChange={(v) => setForm((f) => ({ ...f, email: v }))}
            />
            <Editable
              label="Mobile"
              value={form.mobile}
              onChange={(v) => setForm((f) => ({ ...f, mobile: v }))}
            />

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="submit"
                disabled={busy}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition"
              >
                {busy ? 'Saving…' : 'Save Changes'}
              </button>
            </div>
          </form>
        )}
      </main>
    </div>
  );
}

function ReadOnly({ label, value }) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">{label}</label>
      <input
        type="text"
        value={value}
        readOnly
        className="w-full px-4 py-2.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-900 text-slate-500 dark:text-slate-400"
      />
    </div>
  );
}

function Editable({ label, value, onChange, type = 'text' }) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">{label}</label>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required
        className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
      />
    </div>
  );
}
