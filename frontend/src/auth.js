/**
 * Tiny session helpers. Reads / writes the JWT + user object in
 * sessionStorage so the tab keeps the user logged in across reloads but
 * clears on close.
 *
 * Keeps the API minimal — pages call these functions directly; no React
 * context is needed because the user identity rarely changes during a
 * session and components only need it when they mount.
 */

const TOKEN_KEY = 'deskflow.token';
const USER_KEY = 'deskflow.user';

export function saveSession(token, user) {
  sessionStorage.setItem(TOKEN_KEY, token);
  sessionStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function getUser() {
  const raw = sessionStorage.getItem(USER_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function logout() {
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(USER_KEY);
}

/** Map a role string to the post-login landing route. */
export function landingFor(role) {
  if (role === 'Employee') return '/tickets';
  if (role === 'IT Agent') return '/agent/queue';
  if (role === 'IT Admin') return '/admin/dashboard';
  return '/login';
}
