-- DeskFlow database schema (SQLite).
-- Four tables matching docs/ARCHITECTURE.md §7 and docs/API_SPECIFICATION.md §6.
-- Loaded automatically by backend/app/db.py the first time the DB is opened.
--
-- Notes:
--   * Foreign-key enforcement must be enabled per connection:
--       PRAGMA foreign_keys = ON;
--     (done in app/db.py)
--   * Enums are enforced with CHECK constraints — keeps invalid values out
--     even if a future caller bypasses the service layer.
--   * Datetimes are stored as ISO-8601 text (datetime('now') in SQLite UTC).

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- USERS — employees, IT agents, and IT admins.
-- employee_id is the natural primary key (user-facing identifier like EMP-001).
-- email is unique (used as the login handle).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    employee_id  TEXT PRIMARY KEY,
    name         TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    email        TEXT NOT NULL UNIQUE,
    mobile       TEXT NOT NULL,
    role         TEXT NOT NULL
                  CHECK (role IN ('Employee', 'IT Agent', 'IT Admin')),
    created_at   TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------------------------------------------------------------------------
-- TICKETS — IT helpdesk tickets.
-- id (INTEGER AUTOINCREMENT) drives the user-facing TKT-XXXX number,
-- which is formatted in the service layer (NFR-05 — unique & sequential,
-- never reused).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tickets (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    raised_by       TEXT NOT NULL REFERENCES users(employee_id),
    assigned_to     TEXT REFERENCES users(employee_id),
    title           TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
    description     TEXT NOT NULL CHECK (length(description) BETWEEN 1 AND 2000),
    category        TEXT NOT NULL
                      CHECK (category IN ('Hardware', 'Software', 'Network', 'Access')),
    priority        TEXT NOT NULL CHECK (priority IN ('P1', 'P2', 'P3')),
    status          TEXT NOT NULL DEFAULT 'Open'
                      CHECK (status IN ('Open', 'In Progress', 'Resolved', 'Closed')),
    notes           TEXT CHECK (notes IS NULL OR length(notes) <= 500),
    resolution_note TEXT,
    sla_target      TEXT NOT NULL,
    sla_breached    INTEGER NOT NULL DEFAULT 0 CHECK (sla_breached IN (0, 1)),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now')),
    resolved_at     TEXT,
    closed_at       TEXT
);

-- Hot-path indexes for the list views (NFR-01 — list must load < 1 s).
CREATE INDEX IF NOT EXISTS idx_tickets_status      ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_assigned_to ON tickets(assigned_to);
CREATE INDEX IF NOT EXISTS idx_tickets_raised_by   ON tickets(raised_by);

-- ---------------------------------------------------------------------------
-- COMMENTS — employee comments on their own open tickets (FR-08, BR-TC-11).
-- Deleted when the parent ticket is deleted (admins can hard-delete tickets).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS comments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id   INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
    author_id   TEXT NOT NULL REFERENCES users(employee_id),
    body        TEXT NOT NULL CHECK (length(body) BETWEEN 1 AND 1000),
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_comments_ticket_id ON comments(ticket_id);

-- ---------------------------------------------------------------------------
-- AUDIT_LOG — append-only log of every state-changing action (NFR-04).
-- The application never updates or deletes rows here.
-- ticket_id uses ON DELETE SET NULL so deletion history survives ticket purges.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id   INTEGER REFERENCES tickets(id) ON DELETE SET NULL,
    actor_id    TEXT NOT NULL REFERENCES users(employee_id),
    action      TEXT NOT NULL
                  CHECK (action IN (
                      'CREATE', 'ASSIGN', 'REASSIGN',
                      'STATUS_CHANGE', 'REOPEN', 'DELETE'
                  )),
    from_value  TEXT,
    to_value    TEXT,
    reason      TEXT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_audit_log_ticket_id ON audit_log(ticket_id);
