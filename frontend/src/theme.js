/**
 * Light / dark mode helpers.
 *
 * Tailwind is configured with `darkMode: 'class'` in index.html, so we
 * just toggle the `dark` class on <html> and Tailwind's `dark:` variants
 * take care of the rest. The chosen theme is persisted in localStorage
 * so it survives reloads.
 *
 * An inline script in index.html runs the same logic *before* React
 * mounts to prevent a flash of the wrong theme on first paint.
 */

const STORAGE_KEY = 'deskflow.theme';

/** Read the current theme: stored choice, else OS preference. */
export function getTheme() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === 'dark' || stored === 'light') return stored;
  } catch (_) { /* ignore */ }
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

/** Persist and apply a theme. */
export function setTheme(theme) {
  try {
    localStorage.setItem(STORAGE_KEY, theme);
  } catch (_) { /* ignore */ }
  applyTheme(theme);
}

/** Apply a theme to the <html> element without persisting. */
export function applyTheme(theme) {
  const root = document.documentElement;
  if (theme === 'dark') root.classList.add('dark');
  else root.classList.remove('dark');
}

/** Flip and return the new theme. */
export function toggleTheme() {
  const next = getTheme() === 'dark' ? 'light' : 'dark';
  setTheme(next);
  return next;
}
