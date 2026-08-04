/**
 * Small reusable badges for ticket status, priority, and SLA flags.
 * Colour palette matches docs/UI_FLOW.md §6.
 */

const STATUS_COLORS = {
  Open: 'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300',
  'In Progress': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/40 dark:text-yellow-300',
  Resolved: 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300',
  Closed: 'bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-300',
};

const PRIORITY_COLORS = {
  P1: 'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300',
  P2: 'bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300',
  P3: 'bg-slate-100 text-slate-600 dark:bg-slate-700 dark:text-slate-300',
};

function pill(extra) {
  return `inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium ${extra}`;
}

export function StatusBadge({ status }) {
  return <span className={pill(STATUS_COLORS[status] ?? 'bg-slate-100 text-slate-600')}>{status}</span>;
}

export function PriorityBadge({ priority }) {
  return <span className={pill(PRIORITY_COLORS[priority] ?? 'bg-slate-100 text-slate-600')}>{priority}</span>;
}

export function SlaBadge({ breached }) {
  if (!breached) return null;
  return <span className={pill('bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300')}>🔴 SLA Breached</span>;
}
