import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ApiError, apiFetch } from '../api.js';
import { landingFor, saveSession } from '../auth.js';
import { TicketIcon } from '../components/icons.jsx';

/**
 * Two-step OTP login matching docs/UI_FLOW.md §2.
 *   1. User enters email + clicks "Generate OTP".
 *   2. OTP box is revealed; user types any 4-digit number + clicks Login.
 *
 * On success we store the JWT + user in sessionStorage and redirect to
 * the role-specific landing page (or wherever the ProtectedRoute bounced
 * us from, if applicable).
 */
export function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from;

  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [otpRequested, setOtpRequested] = useState(false);
  const [requestError, setRequestError] = useState(null);
  const [loginError, setLoginError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleRequestOtp(e) {
    e.preventDefault();
    setRequestError(null);
    setBusy(true);
    try {
      await apiFetch('/auth/login', { method: 'POST', body: { email } });
      setOtpRequested(true);
    } catch (err) {
      setRequestError(err instanceof ApiError ? err.message : 'Failed to send OTP');
    } finally {
      setBusy(false);
    }
  }

  async function handleVerify(e) {
    e.preventDefault();
    setLoginError(null);
    setBusy(true);
    try {
      const res = await apiFetch('/auth/verify-otp', {
        method: 'POST',
        body: { email, otp },
      });
      const { token, user } = res.data;
      saveSession(token, user);
      navigate(redirectTo || landingFor(user.role), { replace: true });
    } catch (err) {
      setLoginError(err instanceof ApiError ? err.message : 'Login failed');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-900 dark:to-slate-800 flex items-center justify-center p-4">
      <main className="w-full max-w-md">
        <Brand />

        <div className="bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-200 dark:border-slate-700 p-8 space-y-5">
          <form onSubmit={handleRequestOtp}>
            <label htmlFor="email" className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
              Email Address
            </label>
            <div className="flex gap-2">
              <input
                id="email"
                type="email"
                required
                placeholder="you@techcorp.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                disabled={otpRequested}
                className="flex-1 px-4 py-2.5 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition disabled:bg-slate-50 dark:disabled:bg-slate-800"
              />
              <button
                type="submit"
                disabled={busy || !email}
                className="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 dark:bg-slate-700 dark:hover:bg-slate-600 disabled:opacity-50 text-white text-sm font-medium rounded-lg whitespace-nowrap transition"
              >
                {otpRequested ? 'Resend OTP' : 'Generate OTP'}
              </button>
            </div>
            {requestError && (
              <p className="mt-2 text-sm text-red-600 dark:text-red-400">{requestError}</p>
            )}
            {otpRequested && !requestError && (
              <p className="mt-2 text-xs text-green-600 dark:text-green-400">OTP sent. Check your inbox (demo mode — any 4 digits work).</p>
            )}
          </form>

          {otpRequested && (
            <form onSubmit={handleVerify} className="border-t border-slate-200 dark:border-slate-700 pt-5 space-y-4">
              <div>
                <label htmlFor="otp" className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                  Enter OTP
                </label>
                <input
                  id="otp"
                  type="text"
                  inputMode="numeric"
                  maxLength={4}
                  pattern="[0-9]{4}"
                  required
                  placeholder="••••"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
                  className="w-full px-4 py-3 rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-700 text-slate-900 dark:text-slate-100 text-center text-2xl tracking-[0.5em] placeholder-slate-300 dark:placeholder-slate-600 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
                />
                <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">Demo mode — enter any 4-digit number (e.g., 1234)</p>
              </div>
              {loginError && <p className="text-sm text-red-600 dark:text-red-400">{loginError}</p>}
              <button
                type="submit"
                disabled={busy || otp.length !== 4}
                className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-medium py-2.5 rounded-lg transition"
              >
                {busy ? 'Signing in…' : 'Login'}
              </button>
            </form>
          )}

          <p className="text-center text-sm text-slate-500 dark:text-slate-400 pt-2">
            Don't have an account?{' '}
            <Link to="/register" className="text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300 font-medium">
              Register
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}

function Brand() {
  return (
    <div className="text-center mb-8">
      <div className="inline-flex items-center gap-2 mb-3">
        <div className="w-12 h-12 bg-blue-600 rounded-2xl flex items-center justify-center text-white">
          <TicketIcon className="w-7 h-7" />
        </div>
        <span className="text-2xl font-bold text-slate-900 dark:text-slate-100">DeskFlow</span>
      </div>
      <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">Welcome back</h1>
      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Sign in with your email and a 4-digit OTP</p>
    </div>
  );
}
