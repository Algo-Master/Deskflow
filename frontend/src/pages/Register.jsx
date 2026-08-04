import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ApiError, apiFetch } from '../api.js';

const ROLES = ['Employee', 'IT Agent', 'IT Admin'];

/**
 * Self-registration form (BRD FR-01). On success we redirect to /login
 * with a flash message so the user immediately knows what to do next.
 */
export function Register() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    employeeId: '',
    name: '',
    email: '',
    mobile: '',
    role: 'Employee',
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
      await apiFetch('/auth/register', { method: 'POST', body: form });
      navigate('/login', {
        replace: true,
        state: { flash: 'Registration successful. Please sign in.' },
      });
    } catch (err) {
      if (err instanceof ApiError) {
        // Map field-level details when the backend returned them.
        if (err.details && err.details.length) {
          const next = {};
          for (const d of err.details) next[d.field] = d.message;
          setFieldErrors(next);
        } else {
          setTopError(err.message);
        }
      } else {
        setTopError('Registration failed');
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-900 dark:to-slate-800 flex items-center justify-center p-4">
      <main className="w-full max-w-md">
        <div className="text-center mb-6">
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">Create your DeskFlow account</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Just five details — no password needed (OTP login).</p>
        </div>

        <form
          onSubmit={handleSubmit}
          className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-200 dark:border-slate-700 p-8 space-y-4"
        >
          {topError && (
            <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-700 text-red-700 dark:text-red-300 text-sm rounded-lg p-3">
              {topError}
            </div>
          )}

          <Field
            label="Employee ID"
            id="employeeId"
            value={form.employeeId}
            onChange={(v) => update('employeeId', v)}
            error={fieldErrors.employeeId}
            placeholder="EMP-0XX"
            required
          />
          <Field
            label="Full Name"
            id="name"
            value={form.name}
            onChange={(v) => update('name', v)}
            error={fieldErrors.name}
            required
          />
          <Field
            label="Email"
            id="email"
            type="email"
            value={form.email}
            onChange={(v) => update('email', v)}
            error={fieldErrors.email}
            required
          />
          <Field
            label="Mobile"
            id="mobile"
            value={form.mobile}
            onChange={(v) => update('mobile', v)}
            error={fieldErrors.mobile}
            required
          />

          <div>
            <label htmlFor="role" className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
              Role
            </label>
            <select
              id="role"
              value={form.role}
              onChange={(e) => update('role', e.target.value)}
              className="w-full px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {ROLES.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            disabled={busy}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-2.5 rounded-lg transition"
          >
            {busy ? 'Creating account…' : 'Register'}
          </button>

          <p className="text-center text-sm text-slate-500 dark:text-slate-400 pt-2">
            Already registered?{' '}
            <Link to="/login" className="text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300 font-medium">
              Sign in
            </Link>
          </p>
        </form>
      </main>
    </div>
  );
}

function Field({ label, id, value, onChange, error, type = 'text', placeholder, required }) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
        {label}
      </label>
      <input
        id={id}
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        placeholder={placeholder}
        className={`w-full px-4 py-2.5 rounded-lg border ${
          error ? 'border-red-400' : 'border-slate-300 dark:border-slate-600'
        } bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition`}
      />
      {error && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{error}</p>}
    </div>
  );
}
