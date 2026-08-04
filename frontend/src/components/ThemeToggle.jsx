import { useState } from 'react';
import { MoonIcon, SunIcon } from './icons.jsx';
import { getTheme, toggleTheme } from '../theme.js';

/**
 * Theme toggle button — renders a sun in dark mode (click to switch to
 * light) or a moon in light mode (click to go dark). Persists to
 * localStorage via theme.js.
 */
export function ThemeToggle() {
  const [theme, setLocal] = useState(() => getTheme());

  function handleClick() {
    setLocal(toggleTheme());
  }

  const next = theme === 'dark' ? 'light' : 'dark';
  return (
    <button
      type="button"
      onClick={handleClick}
      aria-label={`Switch to ${next} mode`}
      title={`Switch to ${next} mode`}
      className="ml-1 p-1.5 rounded-md text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-700 dark:hover:text-slate-100 transition"
    >
      {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
    </button>
  );
}
