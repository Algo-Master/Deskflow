# DeskFlow — Implementation Plan

## Tech Stack

| Tier | Technology | Reason |
|------|-----------|--------|
| **Frontend (Tier 1)** | React 18 + Vite + React Router (Tailwind via CDN) | Component reuse, fast HMR, browser routing. Tailwind CDN keeps the dep count to 5 packages. |
| **Backend (Tier 2)** | Python + FastAPI + Uvicorn | 4 pure-Python deps; auto OpenAPI docs; async-friendly for SLA scheduler |
| **Database (Tier 3)** | SQLite via `sqlite3` stdlib | Zero install; ships with Python; sufficient for 4 tables |
| **Auth** | `pyjwt` (pure Python) | Mock OTP — any 4-digit number accepted |

**Python `requirements.txt`:** `fastapi`, `uvicorn`, `pyjwt`, `email-validator`

**npm `package.json` (frontend):** `react`, `react-dom`, `react-router-dom`, `vite`, `@vitejs/plugin-react`

---

## Repository Layout

```
Deskflow2/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + startup hook
│   │   ├── config.py            # JWT secret, SLA targets, DB path
│   │   ├── db.py                # SQLite connection helper
│   │   ├── deps.py              # get_current_user() + require_role()
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── scheduler.py         # 5-min SLA + 24h auto-close asyncio task
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── tickets.py
│   │   │   ├── comments.py
│   │   │   └── dashboard.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── ticket_service.py
│   │   │   ├── assignment_service.py
│   │   │   ├── sla_service.py
│   │   │   └── audit_service.py
│   │   └── repositories/
│   │       ├── user_repo.py
│   │       ├── ticket_repo.py
│   │       ├── comment_repo.py
│   │       └── audit_repo.py
│   └── requirements.txt
├── frontend/
│   ├── index.html               # Vite entry + Tailwind CDN
│   ├── package.json             # 5 deps total
│   ├── vite.config.js           # dev server on :8080 (matches backend CORS)
│   └── src/
│       ├── main.jsx             # Router root
│       ├── App.jsx              # Route table
│       ├── api.js               # fetch wrapper + JWT helpers
│       ├── auth.js              # sessionStorage helpers + role decode
│       ├── components/
│       │   ├── TopNav.jsx       # role-aware nav
│       │   ├── ProtectedRoute.jsx
│       │   └── StatusBadge.jsx
│       └── pages/
│           ├── Login.jsx
│           ├── Register.jsx
│           ├── Profile.jsx
│           ├── employee/
│           │   ├── Tickets.jsx
│           │   ├── CreateTicket.jsx
│           │   └── TicketDetail.jsx
│           ├── agent/
│           │   ├── Queue.jsx
│           │   ├── Unassigned.jsx
│           │   └── TicketWork.jsx
│           └── admin/
│               ├── Dashboard.jsx
│               ├── AllTickets.jsx
│               └── TicketAdmin.jsx
├── database/
│   ├── schema.sql               # 4 tables + indexes
│   ├── seed.sql                 # demo users (1 admin, 2 agents, 2 employees)
│   └── deskflow.db              # auto-generated on first run
└── docs/                        # existing spec files (unchanged)
```

---

## Run Commands

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 3000

# Frontend (first time only)
cd frontend
npm install

# Frontend dev server
npm run dev          # serves on http://localhost:8080 with HMR
```

---

## Phase 1 — Database & Project Skeleton

- [x] **Step 1** — Create backend folders (`backend/app/routes`, `backend/app/services`, `backend/app/repositories`) and `backend/requirements.txt` with the 4 pip deps. _Frontend folders deferred to Phase 7 — no value in creating empty placeholders now._
- [x] **Step 2** — Write `database/schema.sql` with 4 tables (`users`, `tickets`, `comments`, `audit_log`) and indexes on `tickets(status)`, `tickets(assigned_to)`, `tickets(raised_by)`.
- [x] **Step 3** — Write `database/seed.sql` with demo users: 1 IT Admin, 2 IT Agents, 2 Employees (so the demo is browseable immediately).
- [x] **Step 4** — Write `backend/app/db.py` — thin `get_connection()` helper using `sqlite3.Row` factory; auto-creates DB file and runs schema on first startup.

---

## Phase 2 — Backend Foundation

- [x] **Step 5** — `app/config.py` — constants: JWT secret (env-driven), 15-min sliding expiry, SLA hours by priority (P1=2, P2=4, P3=8), DB path, CORS origins, dev-mode flag.
- [x] **Step 6** — `app/schemas.py` — Pydantic models for every request/response in the API spec plus `ApiResponse`/`ApiListResponse`/`ErrorResponse` envelopes. Field names match the camelCase JSON contract 1:1.
- [x] **Step 7** — `app/deps.py` — `get_db()`, `get_current_user()` JWT-verify dependency + `require_role(*roles)` factory. Plus supporting `app/security.py` (JWT encode/decode) and `app/exceptions.py` (domain exception hierarchy).
- [x] **Step 8** — `app/main.py` — FastAPI app with `lifespan`, CORS locked to `http://localhost:8080`, global `DeskFlowError` handler returning the documented error envelope, health endpoint at `/`, all 5 routers mounted. _Scheduler hook is stubbed inside lifespan; populated in Phase 5._
- [x] **Step 9** — All four repository files (`user_repo.py`, `ticket_repo.py`, `comment_repo.py`, `audit_repo.py`) — pure parameterised SQL, no business logic. Includes 5 empty router stub files (`routes/{auth,users,tickets,comments,dashboard}.py`) so phases 3–6 only add endpoints, never restructure `main.py`.

---

## Phase 3 — Auth & User Module (FR-01 to FR-03)

- [x] **Step 10** — `auth_service.register()` — uniqueness check on `employeeId` + `email`; returns 409 on conflict. Two-layer defence (pre-check + `IntegrityError` catch). Emails normalised to lower-case before storage.
- [x] **Step 11** — `auth_service.request_otp()` — verifies email exists in DB; no OTP actually generated. Returns the documented 404 `"Email not found. Please register first"` for unknown emails.
- [x] **Step 12** — `auth_service.verify_otp()` — accepts any 4-digit number (Pydantic-enforced format); issues JWT with `{sub: employeeId, role, exp}`. Unknown email returns 401 `"Invalid OTP"` to avoid email enumeration.
- [x] **Step 13** — `GET /users/me` + `PATCH /users/me` — profile read + update (`name`, `mobile`, `email` only). `employeeId`/`role` rejected by the schema. Empty PATCH body returns 400; duplicate email returns 409.
- [x] **Bonus** — Added a global `HTTPException` handler in `main.py` so FastAPI's own 401s (missing/invalid Bearer header) also return the documented `{success, error: {code, message}}` envelope instead of `{detail: ...}`.

---

## Phase 4 — Ticket Core (FR-04 to FR-08, FR-13 to FR-17)

- [x] **Step 14** — `ticket_service.create_ticket()` — sequential `TKT-XXXX` numbering (`INTEGER AUTOINCREMENT` -> formatted in `_format.format_ticket_no`), `sla_target = now + sla_hours(priority)`, atomic `CREATE` audit entry.
- [x] **Step 15** — `ticket_service.list_tickets()` — role-filtered (Employee = own, Agent = assigned + unassigned pool, Admin = all). All filters wired: `status`, `category`, `priority`, `slaBreach`, `unassigned`, `page`, `limit` (1–100). Returns `count` + `totalPages`.
- [x] **Step 16** — `ticket_service.get_ticket()` — access enforced by shared `_access.ensure_view_access` helper. Returns full payload incl. `statusHistory` (built from `audit_log`) and `comments`. Unauthorised caller gets 404 (not 403) so the API doesn't reveal whether the ticket exists.
- [x] **Step 17** — `ticket_service.change_status()` — enforces `Open -> In Progress -> Resolved` (no skipping = 422), assignee-only (403 otherwise), resolution note required when Resolved (Pydantic + service double-check).
- [x] **Step 18** — `ticket_service.reopen_ticket()` — original owner only, 24-hour window enforced via `config.REOPEN_WINDOW_HOURS`, `reason` mandatory. Ticket goes back to `Open` with `resolved_at` cleared.
- [x] **Step 19** — `ticket_service.delete_ticket()` — Admin (any), Employee (own, Open/Closed only), Agent (403). Audit `DELETE` entry written before the row goes; FK `ON DELETE SET NULL` auto-nulls the audit's `ticket_id` while `from_value` preserves the `TKT-XXXX` for traceability.
- [x] **Step 20** — `comment_service.add_comment()` (Employee, own ticket, Open status only) + `comment_service.list_comments()` (owner / assignee / admin). Routes in [comments.py](backend/app/routes/comments.py).
- [x] **Bonus** — Added `RequestValidationError` handler in `main.py` so Pydantic body/query validation failures return the documented envelope with HTTP 400 (`VALIDATION_ERROR`) and field-level `details`, instead of FastAPI's default `{detail: [...]}` at 422.

---

## Phase 5 — Assignment & SLA (FR-09 to FR-12, FR-18 to FR-21)

- [x] **Step 21** — `assignment_service.assign()` — Admin overwrites any assignee (target must be `IT Agent`, else 400); Agent self-assigns via atomic `UPDATE ... WHERE assigned_to IS NULL` -> 409 CONFLICT if claimed concurrently. Agents trying to assign someone else get 403.
- [x] **Step 22** — `assignment_service.reassign()` — currently-assigned agent only (403 otherwise), mandatory `comment` (400 via Pydantic), self-reassign blocked (422), `REASSIGN` audit entry with comment.
- [x] **Step 23** — `sla_service.is_breached(row)` is a pure check used inside `ticket_service` row-mappers, so `GET /tickets` and `GET /tickets/{n}` always report current breach state regardless of when the scheduler last ran.
- [x] **Step 24** — `scheduler.py` — asyncio loop launched from the `lifespan` hook in `main.py`, runs every 5 min (`SLA_SCHEDULER_INTERVAL_SECONDS`); `sla_service.run_scan()` flags overdue tickets and auto-closes Resolved tickets older than 24h. `POST /api/v1/dev/run-sla-scan` triggers the same scan on demand (gated by `DEV_MODE`).

---

## Phase 6 — Dashboards (FR-22 to FR-25)

- [x] **Step 25** — `GET /dashboard/admin` — KPI counts (`open`, `inProgress`, `resolvedToday`, `slaBreached`), `unassignedOver30Min` list (with computed `minutesUnassigned`), and breach breakdowns by category and priority (always present with zero defaults so the UI renders predictably).
- [x] **Step 26** — `GET /dashboard/admin/weekly-report` — totals + avg resolution time (minutes) + breach count by category. Accepts `?weekOf=YYYY-MM-DD`; defaults to the week containing today. Week boundaries are Monday → Sunday in UTC.
- [x] **Step 27** — `GET /dashboard/agent` — the agent's own tickets grouped into `open` / `inProgress` / `resolved`. Reuses `ticket_repo.list_with_filters`.
- [x] **Step 28** — `GET /dashboard/employee` — the employee's tickets with per-stage indicators (`open`, `inProgress`, `resolved`, `closed`), each carrying a `reached` flag and `at` timestamp. `inProgress.at` is sourced from the first matching `STATUS_CHANGE` in `audit_log`.

---

## Phase 7 — Frontend Wiring (React + Vite)

The existing `wireframes/*.html` files become **visual references** — each one maps 1:1 to a React component, keeping the same Tailwind classes and layout. We don't move them; we rebuild them as JSX.

- [x] **Step 29** — Scaffolded React 18 + Vite + React Router in `frontend/` (5 npm deps total, JavaScript template per project decision). Vite dev server locked to port 8080 in `vite.config.js`. Tailwind via CDN inside `index.html`. 66 packages installed cleanly from the corporate jfrog npm mirror.
- [x] **Step 30** — `src/api.js` exports `apiFetch(path, opts)` (auto-prepends base URL + Bearer token, throws typed `ApiError`, redirects to `/login` on 401). `src/auth.js` provides session helpers (`saveSession`, `getUser`, `getToken`, `logout`, `landingFor(role)`). `src/hooks/useFetch.js` is a tiny pattern wrapper so every page does `const { data, loading, error, reload } = useFetch('/path')`.
- [x] **Step 31** — Routing + auth pages: `main.jsx` wires `BrowserRouter`; `App.jsx` declares the full route table from UI_FLOW.md §7 incl. role-aware `/tickets/:id` dispatcher; `components/ProtectedRoute.jsx` redirects unauthed users to `/login` and wrong-role users to their landing; `components/TopNav.jsx` renders role-specific nav; `components/StatusBadge.jsx` reusable pills. Pages implemented: `Login.jsx` (two-step OTP), `Register.jsx` (with field-level error mapping), `Profile.jsx` (read-only employeeId/role, editable name/email/mobile).
- [x] **Step 32** — Employee pages. `pages/employee/Tickets.jsx` (list + status filter pills, empty state, create button), `CreateTicket.jsx` (full form with category/priority dropdowns + field-level error mapping), `TicketDetail.jsx` (description, notes, assignee, resolution, comments, status timeline, conditional `Add Comment` form for Open, `Reopen Ticket` form for Resolved within 24h, `Delete Ticket` for own Open/Closed).
- [x] **Step 33** — Agent pages. `pages/agent/Queue.jsx` (assigned tickets grouped Open / In Progress / Resolved), `Unassigned.jsx` (pool with one-click `Assign to Me` per row, refetches on success), `TicketWork.jsx` (status-driven action panel: `Start Working`, `Mark Resolved` form with note, `Reassign` form with agent dropdown + comment).
- [x] **Step 34** — Admin pages. `pages/admin/Dashboard.jsx` (4 KPI cards link-deep into filtered All-Tickets, unassigned-30-min alerts, SLA breakdowns by category/priority, weekly summary report), `AllTickets.jsx` (filter bar + URL-synced search params so KPI deep-links work, pagination), `TicketAdmin.jsx` (assign dropdown using `/users/agents`, full audit trail panel using `/tickets/{n}/audit-trail`, danger-zone delete).
- [x] **Bonus** — Two minimal backend endpoints added to make the wireframe UIs work: `GET /users/agents` (admin + agent, for the assign/reassign dropdowns) and `GET /tickets/{ticket_no}/audit-trail` (admin only, includes ASSIGN / REASSIGN entries that `statusHistory` omits). Plus a role pill next to the DeskFlow brand in TopNav matching the wireframe colours (Employee = blue, IT Agent = purple, IT Admin = rose).

---

## Phase 8 — Verification

- [ ] **Step 35** — End-to-end walkthrough: register Employee + Agent + Admin → Employee creates 3 tickets (P1/P2/P3) → Admin assigns one, Agent self-assigns another → Agent: Open → In Progress → Resolved → Employee reopens within 24h → confirm ticket back to Open.
- [ ] **Step 36** — Trigger `POST /dev/run-sla-scan` manually to validate SLA breach flagging and 24h auto-close without waiting 5 min.
- [ ] **Step 37** — Inspect `audit_log` table after each scenario; confirm every status change, assignment, reopen, and delete has a logged entry (NFR-04).
- [ ] **Step 38** — Role-isolation checks: log in as Employee A, call `GET /api/v1/tickets/TKT-XXXX` for Employee B's ticket → expect 403 or 404. Log in as IT Agent, call `DELETE /api/v1/tickets/TKT-XXXX` → expect 403.

---

## Out of Scope (per BRD §5)

- Email / SMS notifications
- File attachments
- Active Directory integration
- Real-time chat with agent
- Export to CSV/Excel
