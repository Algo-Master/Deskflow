# DeskFlow — System Architecture

**Project**: DeskFlow — IT Helpdesk Ticket System
**Version**: 1.0
**Date**: June 28, 2026
**Status**: Approved for Capstone Implementation

> Architecture follows the **SOLID principles** (Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion). The design is intentionally kept simple — a three-tier web application with one background worker — to match the capstone scope defined in [BRD.txt](BRD.txt).

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [System Context (C1)](#2-system-context-c1)
3. [Container Diagram (C2)](#3-container-diagram-c2)
4. [Component Diagram (C3) — Backend Tier](#4-component-diagram-c3--backend-tier)
5. [Data Flow — Key Scenarios](#5-data-flow--key-scenarios)
6. [Role-Access Matrix](#6-role-access-matrix)
7. [Data Model (ER Diagram)](#7-data-model-er-diagram)
8. [Deployment View](#8-deployment-view)
9. [Architecture Decisions](#9-architecture-decisions)
10. [Quality Attributes](#10-quality-attributes)
11. [SOLID Principles Applied](#11-solid-principles-applied)

---

## 1. Architecture Overview

DeskFlow is an internal, single-tenant IT helpdesk web application built as a **strict 3-tier architecture**. The three tiers are physically and logically decoupled — each tier can be developed, deployed, replaced, and scaled independently. Only the **database engine is fixed (SQLite)**; the Frontend and Backend tiers are technology-agnostic and communicate only through the documented REST contract.

| Tier | Responsibility | Talks to | Technology |
|------|----------------|----------|------------|
| **1. Presentation (Frontend)** | Renders UI, captures user input, calls REST API. Holds **no** business rules. | Backend over HTTPS (JSON) | Tech-agnostic — any web UI that can call REST and store a JWT |
| **2. Application (Backend)** | Owns all business rules, validation, role enforcement, SLA logic, and the ticket lifecycle. Stateless. | Frontend (inbound JSON) / Database (outbound SQL) | Tech-agnostic — any framework that can serve REST and connect to SQLite |
| **3. Data (Database)** | Persists users, tickets, comments, and audit log. **No** business logic in the DB (no triggers/stored procs). | Backend only | **SQLite** (fixed) |

A lightweight **SLA scheduler** (inside the Backend tier) runs every 5 minutes to flag SLA breaches and auto-close tickets that have been `Resolved` for more than 24 hours (BR-TR-07, BR-SLA-*).

**Decoupling rules (non-negotiable):**

- The Frontend never touches SQLite directly. All data flows through the REST API.
- The Database never knows who the caller is — authorization is the Backend's job.
- The Backend depends on a database **interface**, not on SQLite-specific features, so the data tier could be swapped later without touching business rules.
- The three tiers live in **three separate folders/repositories** (`frontend/`, `backend/`, `database/`) and can be started independently during development.

**Primary quality attributes:**
- **Simplicity** — one frontend app, one backend service, one database file.
- **Decoupling** — tier-to-tier contracts are explicit and minimal (REST + a repository interface).
- **Auditability** — every state change is recorded (NFR-04).
- **Role-based security** — strict separation between Employee / IT Agent / IT Admin enforced in the Backend (NFR-02).

---

## 2. System Context (C1)

Shows who interacts with DeskFlow and what sits outside its boundary.

```mermaid
graph TB
    Employee["Employee<br/>(raises &amp; tracks tickets)"]
    Agent["IT Agent<br/>(resolves tickets)"]
    Admin["IT Admin<br/>(assigns &amp; monitors)"]

    DeskFlow["DeskFlow<br/>IT Helpdesk System"]

    Employee -->|"Browser (HTTPS)"| DeskFlow
    Agent -->|"Browser (HTTPS)"| DeskFlow
    Admin -->|"Browser (HTTPS)"| DeskFlow
```

**External systems**: None. Email/SMS notifications, Active Directory integration, and file storage are explicitly **out of scope** (BRD §5).

---

## 3. Container Diagram (C2) — The 3 Tiers

The three decoupled tiers and the contracts between them. Each tier is a separate deployable unit.

```mermaid
graph TB
    User["User (Browser)"]

    subgraph Tier1["Tier 1 — Presentation (Frontend)"]
        UI["Web UI<br/>Renders pages, calls REST,<br/>stores JWT in memory/storage"]
    end

    subgraph Tier2["Tier 2 — Application (Backend)"]
        API["REST API Service<br/>Business rules, auth,<br/>role enforcement"]
        Sched["SLA Scheduler<br/>Runs every 5 min<br/>(BR-SLA, BR-TR-07)"]
    end

    subgraph Tier3["Tier 3 — Data (Database)"]
        DB[("SQLite database file<br/>users, tickets,<br/>comments, audit_log")]
    end

    User -->|"HTTPS"| UI
    UI -->|"JSON over HTTPS<br/>Bearer JWT"| API
    API -->|"SQL (via repository layer)"| DB
    Sched -->|"SQL (read + update)"| DB
```

| Tier | Container | Responsibility | Technology |
|------|-----------|----------------|------------|
| 1 | Web UI | Renders forms and ticket lists; calls the REST API. Holds no business logic. | **Not fixed** — see [§8 AD-02](#8-architecture-decisions) |
| 2 | REST API Service | Authenticates users, enforces all business rules, exposes the endpoints in [API_SPECIFICATION.md](API_SPECIFICATION.md). | **Not fixed** — see [§8 AD-03](#8-architecture-decisions) |
| 2 | SLA Scheduler | Periodically flags SLA-breached tickets and auto-closes stale `Resolved` tickets. Lives inside the Backend deployable. | Same as Backend |
| 3 | Database | Persists all domain data and the audit log. | **SQLite** (fixed) — single file on disk |

### Tier contracts (the only things that cross a tier boundary)

| From → To | Contract | Format |
|-----------|----------|--------|
| Frontend → Backend | REST API in [API_SPECIFICATION.md](API_SPECIFICATION.md) | JSON over HTTPS, `Authorization: Bearer <jwt>` |
| Backend → Database | Repository interfaces (see [§4](#4-component-diagram-c3--api-service)) | SQL (ANSI-subset supported by SQLite) |

These two contracts are the **only** coupling points. Anything else is an internal implementation detail of a single tier.

---

## 4. Component Diagram (C3) — Backend Tier

Inside the Backend tier. The layers map directly to the SOLID principles — each component has **one reason to change** (SRP) and depends on **abstractions, not concrete implementations** (DIP). This internal layering is independent of any specific framework.

```mermaid
graph TB
    subgraph Routes["1. Routes / Controllers (HTTP layer)"]
        AuthC["AuthController"]
        TicketC["TicketController"]
        UserC["UserController"]
        DashC["DashboardController"]
    end

    subgraph Middleware["2. Middleware"]
        AuthMW["authMiddleware<br/>(JWT, 15-min sliding)"]
        RoleMW["roleGuard<br/>(Employee/Agent/Admin)"]
        ErrorMW["errorHandler"]
    end

    subgraph Services["3. Services (Business Rules)"]
        AuthS["AuthService"]
        TicketS["TicketService<br/>(lifecycle, BR-TR-*)"]
        AssignS["AssignmentService<br/>(BR-TA-*)"]
        SlaS["SlaService<br/>(BR-SLA-*)"]
        AuditS["AuditService<br/>(NFR-04)"]
    end

    subgraph Repos["4. Repositories (Data Access)"]
        UserR["IUserRepository"]
        TicketR["ITicketRepository"]
        CommentR["ICommentRepository"]
        AuditR["IAuditRepository"]
    end

    DB[("Database")]

    Routes --> Middleware
    Middleware --> Services
    TicketC --> TicketS
    TicketC --> AssignS
    AuthC --> AuthS
    DashC --> SlaS
    TicketS --> TicketR
    TicketS --> AuditS
    AssignS --> TicketR
    AssignS --> AuditS
    AuthS --> UserR
    SlaS --> TicketR
    AuditS --> AuditR
    Repos --> DB
```

### Component responsibilities

| Component | Responsibility | SOLID note |
|-----------|----------------|------------|
| `AuthController` | Parse auth HTTP requests, delegate to `AuthService`. | SRP — only HTTP concerns. |
| `TicketController` | CRUD + status endpoints for tickets. | SRP. |
| `authMiddleware` | Verify JWT and refresh sliding 15-min expiry. | SRP — auth only. |
| `roleGuard` | Reject requests whose JWT role is not allowed for the route. | OCP — new roles added by extending an enum, no controller changes. |
| `TicketService` | Enforces ticket lifecycle (BR-TR-01..10) and creation rules (BR-TC-*). | SRP — pure business logic, no HTTP, no SQL. |
| `AssignmentService` | Enforces assignment rules (BR-TA-*), including 30-min unassigned flag. | SRP. |
| `SlaService` | Calculates SLA breach status, used by both API responses and the scheduler. | DIP — both callers depend on the same abstraction. |
| `AuditService` | Writes immutable audit log entries (NFR-04). | SRP. |
| `I*Repository` | Abstract data access. Concrete implementations issue SQL against SQLite. | DIP + ISP — services depend on small role-specific interfaces, not on SQLite directly. Swapping the data tier later means replacing only these implementations. |

---

## 5. Data Flow — Key Scenarios

### 5.1 Employee creates a ticket (FR-04, BR-TC-*)

```mermaid
sequenceDiagram
    actor E as Employee (Browser)
    participant API as TicketController
    participant MW as authMiddleware + roleGuard
    participant S as TicketService
    participant R as ITicketRepository
    participant A as AuditService
    participant DB as Database

    E->>API: POST /api/v1/tickets { title, description, category, priority }
    API->>MW: Verify JWT, require role=Employee
    MW-->>API: OK (user context)
    API->>S: createTicket(userCtx, payload)
    S->>S: Validate category, priority (BR-TC-03/04)
    S->>R: insert(ticket with status=Open, created_at=now)
    R->>DB: INSERT tickets
    DB-->>R: TKT-0042
    S->>A: log(actor, "CREATE", TKT-0042)
    A->>DB: INSERT audit_log
    S-->>API: ticket DTO
    API-->>E: 201 Created
```

### 5.2 SLA breach check (NFR-03, BR-SLA-*)

```mermaid
sequenceDiagram
    participant Sched as SLA Scheduler (every 5 min)
    participant Sla as SlaService
    participant R as ITicketRepository
    participant DB as SQLite

    Sched->>Sla: scanForBreaches()
    Sla->>R: findOpenTicketsOlderThanSlaTarget()
    R->>DB: SELECT ... WHERE status IN ('Open','In Progress') AND now - created_at > sla_for(priority)
    DB-->>R: list of breached tickets
    R-->>Sla: list
    Sla->>R: markSlaBreached(ids)
    R->>DB: UPDATE tickets SET sla_breached = 1
    Sched-->>Sched: also auto-close Resolved tickets older than 24h (BR-TR-07)
```

### 5.3 IT Agent resolves a ticket (FR-13, FR-14, BR-TR-01..03)

```mermaid
sequenceDiagram
    actor Ag as IT Agent
    participant API as TicketController
    participant S as TicketService
    participant R as ITicketRepository
    participant A as AuditService

    Ag->>API: PATCH /tickets/TKT-0042/status { status: "Resolved", note: "..." }
    API->>S: changeStatus(userCtx, id, "Resolved", note)
    S->>R: findById(TKT-0042)
    R-->>S: ticket (status=In Progress, assignee=Ag)
    S->>S: Enforce: assignee must equal Ag (BR-TR-02)
    S->>S: Enforce: transition In Progress → Resolved (BR-TR-01)
    S->>S: Enforce: resolution note non-empty (BR-TR-03)
    S->>R: update(status=Resolved, resolved_at=now, note)
    S->>A: log(Ag, "RESOLVE", TKT-0042)
    S-->>API: updated ticket
    API-->>Ag: 200 OK
```

---

## 6. Role-Access Matrix

Defines **who can do what** across the system. Enforced by `roleGuard` middleware in the Backend tier (NFR-02). The Frontend must also respect these rules in the UI (hide/disable actions), but the Backend is the authority.

### 6.1 Endpoint-level access

| Action / Endpoint | Employee | IT Agent | IT Admin | Source |
|-------------------|:--------:|:--------:|:--------:|--------|
| Register (`POST /auth/register`) | ✅ | ✅ | ✅ | FR-01 |
| Login / Verify OTP | ✅ | ✅ | ✅ | FR-02 |
| Update own profile | ✅ | ✅ | ✅ | FR-03 |
| **Create ticket** | ✅ | ❌ | ❌ | BR-TC-10 |
| View own tickets | ✅ | — | — | BR-RD-01 |
| Comment on own open ticket | ✅ | ❌ | ❌ | BR-TC-11 |
| Reopen resolved ticket (within 24h) | ✅ | ❌ | ❌ | BR-TR-04 |
| Delete ticket (own, Open/Closed only) | ✅ | ❌ | — | BR-TR-09, GAP-03 |
| **Self-assign unassigned ticket** | ❌ | ✅ | ❌ | BR-TA-02 |
| Reassign ticket (with comment) | ❌ | ✅ | ❌ | BR-TA-04 |
| Update ticket status (Open→In Progress→Resolved) | ❌ | ✅ (own) | ❌ | BR-TR-02 |
| View assigned queue | — | ✅ | — | BR-RD-02 |
| View unassigned ticket pool | — | ✅ | — | BR-RD-02 |
| **Assign ticket to any agent** | ❌ | ❌ | ✅ | BR-TA-01 |
| View all tickets (any owner/status) | ❌ | ❌ | ✅ | BR-RD-03 |
| View admin dashboard (metrics, SLA) | ❌ | ❌ | ✅ | FR-22 |
| View weekly summary report | ❌ | ❌ | ✅ | FR-24 |
| Delete any ticket | ❌ | ❌ | ✅ | BR-TR-09 |

**Legend:** ✅ = allowed, ❌ = forbidden, — = not applicable to this role's UI

### 6.2 Data visibility rules

| Data scope | Employee | IT Agent | IT Admin |
|------------|----------|----------|----------|
| Tickets visible | Only self-raised | Assigned to self + unassigned pool | All tickets |
| Dashboard metrics | Own ticket status tracker | Own queue grouped by status | System-wide: open, in-progress, resolved today, SLA breached |
| Audit log | ❌ | ❌ | Read-only (implicit via dashboard) |

### 6.3 Status transition permissions

| Transition | Who can trigger | Condition |
|------------|-----------------|-----------|
| → **Open** (create) | Employee | Valid payload (BR-TC-03/04) |
| Open → **In Progress** | Assigned IT Agent | Must be current assignee (BR-TR-02) |
| In Progress → **Resolved** | Assigned IT Agent | Resolution note required (BR-TR-03) |
| Resolved → **Open** (reopen) | Original Employee | Within 24h + reopen reason (BR-TR-04/05) |
| Resolved → **Closed** (auto) | SLA Scheduler | 24h elapsed since `resolved_at` (BR-TR-07) |

---

## 7. Data Model (ER Diagram)

Kept deliberately small — four tables cover every business rule.

```mermaid
erDiagram
    USERS ||--o{ TICKETS : "raises"
    USERS ||--o{ TICKETS : "assigned_to"
    TICKETS ||--o{ COMMENTS : "has"
    TICKETS ||--o{ AUDIT_LOG : "tracked_by"
    USERS ||--o{ AUDIT_LOG : "actor"

    USERS {
        string employee_id PK
        string name
        string email UK
        string mobile
        string role "Employee|IT Agent|IT Admin"
        datetime created_at
    }

    TICKETS {
        string ticket_no PK "TKT-XXXX"
        string raised_by FK
        string assigned_to FK "nullable"
        string title
        text description
        string category "Hardware|Software|Network|Access"
        string priority "P1|P2|P3"
        string status "Open|In Progress|Resolved|Closed"
        text resolution_note "nullable"
        boolean sla_breached
        datetime created_at
        datetime resolved_at "nullable"
    }

    COMMENTS {
        int id PK
        string ticket_no FK
        string author FK
        text body
        datetime created_at
    }

    AUDIT_LOG {
        int id PK
        string ticket_no FK
        string actor FK
        string action "CREATE|ASSIGN|REASSIGN|STATUS_CHANGE|REOPEN|DELETE"
        string from_value "nullable"
        string to_value "nullable"
        datetime created_at
    }
```

---

## 8. Deployment View

For the capstone, the three tiers run on a single host but as **separate, independently startable processes / artifacts**. This preserves the 3-tier decoupling even on one machine.

```mermaid
graph LR
    User["Browser"]

    subgraph Host["Single Host (dev laptop or VM)"]
        subgraph T1["Tier 1"]
            FE["Frontend process<br/>serves UI on its own port"]
        end
        subgraph T2["Tier 2"]
            BE["Backend process<br/>REST API + SLA scheduler"]
        end
        subgraph T3["Tier 3"]
            File[("SQLite database file")]
        end
    end

    User -->|HTTPS| FE
    FE -->|JSON / HTTPS| BE
    BE -->|file I/O| File
```

**Repository layout (decoupled):**

```
deskflow/
├── frontend/    # Tier 1 — UI only, calls REST. No DB access.
├── backend/     # Tier 2 — REST API + SLA scheduler + business rules.
├── database/    # Tier 3 — SQLite file + schema/migration scripts.
└── docs/        # Specs (this folder)
```

The REST API and the SLA scheduler live in the same Backend process to keep operations trivial. Splitting the scheduler into its own process later requires no code changes — only a different entry point — because both already depend on `SlaService` through an abstraction (DIP).

---

## 9. Architecture Decisions

| # | Decision | Choice | Rationale |
|---|----------|--------|-----------|
| AD-01 | Architecture style | Decoupled **3-tier** (Frontend / Backend / Database) | Smallest architecture that still allows each tier to evolve independently. |
| AD-02 | Frontend technology | **Open** — chosen at implementation time | Tier 1 only depends on the REST contract; any UI technology that can call REST and store a JWT works. |
| AD-03 | Backend technology | **Open** — chosen at implementation time | Tier 2 only depends on the REST contract (inbound) and the SQLite driver (outbound). |
| AD-04 | Database | **SQLite** (fixed) | Zero-install, file-based, ACID — sufficient for sequential ticket numbers (NFR-05), audit log, and capstone load. |
| AD-05 | Inter-tier contract | REST + JSON over HTTPS, documented in [API_SPECIFICATION.md](API_SPECIFICATION.md) | Single source of truth; lets Frontend and Backend be built and tested independently. |
| AD-06 | Auth | JWT bearer token, 15-min sliding expiry | Stateless on the server; matches BR-UM-09. |
| AD-07 | OTP | Mocked — any 4-digit value accepted | BR-UM-05; no SMS gateway in scope. |
| AD-08 | SLA breach detection | Scheduled job every 5 minutes inside the Backend tier | Meets NFR-03; lazy on-demand calculation also allowed by NFR-03. |
| AD-09 | Audit log storage | Same SQLite DB, dedicated `audit_log` table | NFR-04; avoids separate logging infrastructure. |
| AD-10 | Backend layering | Controllers → Services → Repositories | Enforces SRP and DIP; keeps business rules out of HTTP and SQL layers. |
| AD-11 | Data-tier coupling | Backend depends on `I*Repository` interfaces, not on SQLite specifics | The data tier can be replaced later without touching business rules. No triggers or stored procedures in SQLite. |

---

## 10. Quality Attributes

| Attribute | Target | How Achieved |
|-----------|--------|--------------|
| Performance | Ticket list loads < 1 s (NFR-01) | SQLite indexes on `tickets(status)`, `tickets(assigned_to)`, `tickets(raised_by)`. |
| Security | Role-based access (NFR-02) | `authMiddleware` + `roleGuard` on every protected route in the Backend tier. |
| Auditability | All state changes logged (NFR-04) | `AuditService` invoked from every state-changing service method. |
| Reliability | Unique sequential ticket numbers (NFR-05) | SQLite `INTEGER PRIMARY KEY AUTOINCREMENT` formatted as `TKT-XXXX` in the Backend. |
| Maintainability | Add a new role or category without rewriting controllers | OCP via enums + `roleGuard`; ISP via small repository interfaces. |
| Testability | Business rules unit-testable without HTTP or DB | Services depend on repository interfaces (DIP) — mocked in tests. |
| Decoupling | Frontend and Backend independently buildable and replaceable | Single REST contract; no shared code between tiers. |

---

## 11. SOLID Principles Applied

| Principle | Where it shows up in DeskFlow |
|-----------|-------------------------------|
| **S — Single Responsibility** | Controllers only translate HTTP ↔ services. Services only enforce business rules. Repositories only do SQL. `AuditService` only writes the audit log. |
| **O — Open/Closed** | Adding a new ticket `Category` or `Priority` means extending an enum, not editing `TicketService`. Adding a new role means adding it to `roleGuard`’s allow-list — no controller changes. |
| **L — Liskov Substitution** | Any `ITicketRepository` implementation (SQLite-backed, in-memory test double) can be dropped into `TicketService` without changing behavior. |
| **I — Interface Segregation** | Repositories are split per aggregate (`IUserRepository`, `ITicketRepository`, `ICommentRepository`, `IAuditRepository`) so each service only depends on what it actually uses — e.g., `AuthService` never sees ticket methods. |
| **D — Dependency Inversion** | High-level services depend on repository **interfaces**, not on the SQLite driver. The SLA scheduler and the API both depend on the same `SlaService` abstraction. The Frontend depends on the REST contract, not on the Backend's internal code. |

---

## Appendix — Source Document Map

| Concern | Document |
|---------|----------|
| Functional & non-functional requirements | [BRD.txt](BRD.txt) |
| Business rules catalog | [BUSINESS_RULES.md](BUSINESS_RULES.md) |
| REST API contract | [API_SPECIFICATION.md](API_SPECIFICATION.md) |
| User stories | [USER_STORIES.md](USER_STORIES.md) |
| UI flow & page inventory | [UI_FLOW.md](UI_FLOW.md) |
| Wireframes (HTML) | [wireframes/index.html](../wireframes/index.html) |
