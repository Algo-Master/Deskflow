/**
 * Single fetch wrapper for every API call.
 *
 * - Prepends the backend base URL (`http://localhost:3000/api/v1`).
 * - Attaches `Authorization: Bearer <token>` automatically when present.
 * - Throws a typed `ApiError` carrying the documented error envelope.
 * - On 401, clears the session and redirects to `/login` (handles
 *   token expiry uniformly across every page).
 *
 * Components are expected to `await apiFetch(...)` and catch `ApiError`
 * for error UI.
 */

import { getToken, logout } from './auth.js';

const API_BASE = 'http://localhost:3000/api/v1';

export class ApiError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details ?? null;
  }
}

/**
 * Make an authenticated JSON request.
 *
 * @param {string} path     URL path beneath /api/v1, e.g. "/tickets"
 * @param {object} opts     Optional fetch overrides
 * @param {string} opts.method   HTTP method (defaults to GET)
 * @param {object} opts.body     JSON body (auto-stringified)
 * @param {object} opts.headers  Extra headers
 * @returns {Promise<object>}    The parsed `data` field from the envelope
 */
export async function apiFetch(path, opts = {}) {
  const { method = 'GET', body, headers = {} } = opts;

  const finalHeaders = {
    'Content-Type': 'application/json',
    ...headers,
  };
  const token = getToken();
  if (token) {
    finalHeaders.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers: finalHeaders,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  // 204 No Content (none of our endpoints currently return this, but
  // guard for it so callers don't choke on JSON.parse('')).
  if (response.status === 204) {
    return null;
  }

  const payload = await response.json().catch(() => ({}));

  if (!response.ok) {
    if (response.status === 401) {
      // Token missing / expired — clear it and bounce to login.
      logout();
      if (window.location.pathname !== '/login') {
        window.location.assign('/login');
      }
    }
    const err = payload.error ?? {};
    throw new ApiError(
      response.status,
      err.code ?? 'ERROR',
      err.message ?? `Request failed (${response.status})`,
      err.details ?? null,
    );
  }

  return payload;
}
