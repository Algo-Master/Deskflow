# DeskFlow — Security Document

**Project**: DeskFlow — IT Helpdesk Ticket System
**Version**: 1.0
**Date**: June 28, 2026
**Applies to**: All tiers — Frontend, Backend, Database
**Prepared using**: Secure-Code instructions + OWASP Top 10 (2021)

> This document covers the threat model, identified vulnerabilities, required mitigations, and the security code-review checklist for DeskFlow. It is a living document — update it whenever a new attack surface is added or a gap is resolved.

---

## Table of Contents

1. [Security Architecture Summary](#1-security-architecture-summary)
2. [Threat Model — STRIDE Analysis](#2-threat-model--stride-analysis)
3. [OWASP Top 10 — Per-Risk Assessment](#3-owasp-top-10--per-risk-assessment)
4. [Identified Vulnerabilities & Fixes](#4-identified-vulnerabilities--fixes)
5. [Authentication & Session Security](#5-authentication--session-security)
6. [Authorization & Access Control](#6-authorization--access-control)
7. [Input Validation & Output Encoding](#7-input-validation--output-encoding)
8. [Data Protection](#8-data-protection)
9. [Error Handling & Logging](#9-error-handling--logging)
10. [API Security](#10-api-security)
11. [Dependency Management](#11-dependency-management)
12. [Security Code-Review Checklist](#12-security-code-review-checklist)
13. [Known Limitations & Residual Risks](#13-known-limitations--residual-risks)
14. [Vulnerability Reporting & Patching SLA](#14-vulnerability-reporting--patching-sla)

---

## 1. Security Architecture Summary

DeskFlow is an **internal, single-tenant** IT helpdesk application. It is not public-facing. All users are TechCorp employees and must be pre-registered.

| Security feature | Mechanism | Where enforced |
|-----------------|-----------|---------------|
| Authentication | JWT bearer token, 15-min sliding expiry | Backend — `authMiddleware` |
| Authorization | Role-based (`Employee / IT Agent / IT Admin`) | Backend — `roleGuard` |
| OTP login | Mocked 4-digit value (capstone) | Backend — `AuthService` |
| Audit trail | Immutable `audit_log` table, written on every state change | Backend — `AuditService` |
| Input validation | Allow-list validation on all request payloads | Backend — Service layer |
| SQL injection prevention | Parameterized queries only; no raw SQL string concatenation | Backend — Repository layer |
| Sensitive data in logs | PII (email, mobile) masked before writing to log | Backend — logging middleware |
| Data-tier isolation | Frontend has **zero** direct database access; all data flows through the REST API | Architecture contract |

---

## 2. Threat Model — STRIDE Analysis

Threat actors: a malicious TechCorp employee, a compromised agent account, or an external attacker who has reached the internal network.

### Trust boundaries

```
[Browser] ──HTTPS──► [Backend REST API] ──SQL──► [SQLite file]
              ↑
       Trust boundary:
       all requests must carry a valid JWT
       and pass roleGuard before reaching
       any business logic
```

### STRIDE threat table

| # | Category | Threat | Asset at risk | Likelihood | Impact | Mitigation |
|---|----------|--------|--------------|:----------:|:------:|------------|
| T-01 | **Spoofing** | Attacker forges a JWT to impersonate another user or role | All protected endpoints | Medium | High | Sign JWT with a strong secret (`HS256` minimum); validate `alg`, `iss`, `aud`, and expiry on every request. Never accept `alg: none`. |
| T-02 | **Spoofing** | OTP brute-force (any 4-digit value is accepted — by design) | Login endpoint | High | High | Rate-limit `/auth/verify-otp` to **5 attempts per email per 15 minutes**; lock account temporarily after limit is hit. See §4 VUL-01. |
| T-03 | **Tampering** | Attacker modifies a ticket's status, assignee, or SLA flag directly via SQL or crafted API call | Ticket data integrity | Low | High | All mutations go through the Service layer which enforces state-machine rules; Repository layer uses parameterized queries only. |
| T-04 | **Tampering** | Employee modifies `employeeId` or `role` via `PATCH /users/me` | Role elevation | Medium | Critical | `employeeId` and `role` are **immutable**; the endpoint explicitly strips these fields even if submitted (BR-UM-08). |
| T-05 | **Repudiation** | User denies performing an action (e.g., deleting a ticket) | Audit trail | Medium | Medium | `AuditService` writes an immutable `audit_log` entry for every CREATE / STATUS_CHANGE / ASSIGN / REASSIGN / REOPEN / DELETE action (NFR-04). |
| T-06 | **Information Disclosure** | Error response leaks stack trace, SQL error, or internal path | API error responses | High | Medium | `errorHandler` middleware returns only a sanitized error code and human-readable message; full error is written to the server log only. |
| T-07 | **Information Disclosure** | Employee A reads Employee B's tickets via direct ticket-number guess (`GET /tickets/TKT-0001`) | Ticket data | Medium | Medium | `TicketService.getTicket()` checks that `raised_by === requestingUser.id` for Employee role; returns `403 Forbidden` otherwise. |
| T-08 | **Information Disclosure** | JWT secret stored in source code or committed to version control | Auth system | High | Critical | JWT secret loaded exclusively from environment variables (`.env` file, never committed). `.env` listed in `.gitignore`. |
| T-09 | **Denial of Service** | High-frequency requests to `/auth/login` or `/tickets` flood the SQLite DB | System availability | Medium | Medium | Rate limiting on all auth endpoints and ticket-list endpoints. SQLite WAL mode enabled. |
| T-10 | **Elevation of Privilege** | IT Agent self-promotes to IT Admin by manipulating the JWT payload | All Admin endpoints | Low | Critical | Backend verifies role from the **signed JWT** issued at login — client cannot modify it without invalidating the signature. Role is never read from the request body. |
| T-11 | **Elevation of Privilege** | Employee accesses an Agent or Admin endpoint by guessing the URL | Agent/Admin endpoints | Medium | High | `roleGuard` middleware runs **before** the controller on every route; route enumeration cannot bypass it. |

---

## 3. OWASP Top 10 — Per-Risk Assessment

| OWASP Risk | Relevant to DeskFlow? | Status | Detail |
|------------|:--------------------:|:------:|--------|
| **A01 — Broken Access Control** | ✅ Yes | ⚠️ Must implement | `roleGuard` + ownership checks in Service layer. See §6. |
| **A02 — Cryptographic Failures** | ✅ Yes | ⚠️ Must implement | JWT secret in env var; HTTPS only; no plain-text sensitive data in DB. See §8. |
| **A03 — Injection** | ✅ Yes | ✅ Mitigated by design | Parameterized queries enforced in Repository layer; no raw SQL string concat allowed. |
| **A04 — Insecure Design** | ✅ Yes | ⚠️ Partially | Mock OTP is a known weak design (capstone constraint). Rate limiting partially compensates. |
| **A05 — Security Misconfiguration** | ✅ Yes | ⚠️ Must implement | CORS must be restricted to the frontend origin; JWT `alg: none` must be rejected; stack traces must be suppressed in responses. |
| **A06 — Vulnerable & Outdated Components** | ✅ Yes | ⚠️ Must check | All Backend and Frontend dependencies must be scanned before first deployment. |
| **A07 — Identification & Authentication Failures** | ✅ Yes | ⚠️ Must implement | Token expiry, sliding window reset, brute-force lockout for OTP. See §5. |
| **A08 — Software & Data Integrity Failures** | ⚠️ Low | ✅ Low risk | Internal tool, no auto-update pipeline, no deserialization of untrusted data. |
| **A09 — Security Logging & Monitoring Failures** | ✅ Yes | ⚠️ Must implement | Auth failures, role violations, and data mutations must all be logged. See §9. |
| **A10 — Server-Side Request Forgery** | ❌ Not applicable | ✅ N/A | Backend makes no outbound HTTP requests (no notifications, no webhooks in scope). |

---

## 4. Identified Vulnerabilities & Fixes

### VUL-01 — OTP Brute-Force (Critical)

| Field | Value |
|-------|-------|
| **OWASP** | A07 — Identification & Authentication Failures |
| **STRIDE** | T-02 Spoofing |
| **Severity** | Critical |
| **Root cause** | Mock OTP accepts any 4-digit value (1000–9999 = 9000 possibilities). Without rate limiting, an attacker can enumerate all values in seconds. |

**Required fix:**

```
RATE LIMIT: POST /auth/verify-otp
  - Max 5 failed attempts per email per 15-minute window
  - On 6th failure → return 429 Too Many Requests
  - Lock the email's OTP window for 15 minutes; reset on successful login
  - Log each failed attempt: { timestamp, email, ip_address, attempt_count }
```

---

### VUL-02 — JWT Secret Hardcoding Risk (Critical)

| Field | Value |
|-------|-------|
| **OWASP** | A02 — Cryptographic Failures |
| **STRIDE** | T-08 Information Disclosure |
| **Severity** | Critical |
| **Root cause** | If the JWT signing secret is written directly in source code or committed to version control, any developer with repository access can forge tokens for any role. |

**Required fix:**

```javascript
// BAD — never do this
const JWT_SECRET = "mysecret123";

// GOOD — load from environment only
const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET) {
  throw new Error("JWT_SECRET environment variable is not set. Refusing to start.");
}
```

- `.env` file must be in `.gitignore`.
- JWT secret must be at least **32 random characters**.
- `alg: none` must be explicitly rejected by the JWT verification middleware.

---

### VUL-03 — Broken Object-Level Authorization on Tickets (High)

| Field | Value |
|-------|-------|
| **OWASP** | A01 — Broken Access Control |
| **STRIDE** | T-07 Information Disclosure |
| **Severity** | High |
| **Root cause** | If `GET /api/v1/tickets/:ticketNo` only checks that the caller is authenticated but not that they **own** the ticket, any employee can read any other employee's ticket by guessing the sequential ticket number. |

**Required fix — in `TicketService.getTicketById()`:**

```
IF caller.role === 'Employee':
    IF ticket.raised_by !== caller.employeeId → return 403 Forbidden
IF caller.role === 'IT Agent':
    IF ticket.assigned_to !== caller.employeeId AND ticket is not in unassigned pool → return 403 Forbidden
IF caller.role === 'IT Admin':
    → always allow
```

---

### VUL-04 — Role Field Mutable via Profile Update (Critical)

| Field | Value |
|-------|-------|
| **OWASP** | A01 — Broken Access Control |
| **STRIDE** | T-04 Tampering / T-10 Elevation of Privilege |
| **Severity** | Critical |
| **Root cause** | If `PATCH /users/me` does not explicitly strip `role` and `employeeId` from the request body before processing, a user could self-promote by sending `{ "role": "IT Admin" }`. |

**Required fix — in `UserService.updateProfile()`:**

```javascript
// SECURITY: Strip immutable fields even if submitted — BR-UM-08
const { name, mobile, email } = requestBody; // destructure only allowed fields
// role and employeeId are never read from the request
```

---

### VUL-05 — Verbose Error Responses (Medium)

| Field | Value |
|-------|-------|
| **OWASP** | A05 — Security Misconfiguration |
| **STRIDE** | T-06 Information Disclosure |
| **Severity** | Medium |
| **Root cause** | Unhandled exceptions that bubble to the default error handler may expose stack traces, file paths, SQLite error details, or column names in the API response. |

**Required fix — global `errorHandler` middleware:**

```javascript
// SECURITY: Never expose internal error details in API responses
app.use((err, req, res, next) => {
  const isDev = process.env.NODE_ENV === 'development';
  // Log the full error server-side
  logger.error({ err, path: req.path, method: req.method });
  // Return only a sanitized message to the client
  return res.status(err.status || 500).json({
    success: false,
    error: {
      code: err.code || 'INTERNAL_ERROR',
      message: isDev ? err.message : 'An unexpected error occurred'
    }
  });
});
```

---

### VUL-06 — CORS Misconfiguration (Medium)

| Field | Value |
|-------|-------|
| **OWASP** | A05 — Security Misconfiguration |
| **Severity** | Medium |
| **Root cause** | Setting `Access-Control-Allow-Origin: *` allows any origin to call the API with a valid JWT, which enables cross-site request attacks if the JWT is stored in `localStorage`. |

**Required fix:**

```javascript
// SECURITY: Restrict CORS to the known frontend origin only
cors({
  origin: process.env.FRONTEND_ORIGIN, // e.g., "http://localhost:5173"
  methods: ['GET', 'POST', 'PATCH', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  credentials: true
})
```

---

### VUL-07 — No Rate Limiting on Auth & Ticket Endpoints (Medium)

| Field | Value |
|-------|-------|
| **OWASP** | A04 — Insecure Design |
| **STRIDE** | T-09 Denial of Service |
| **Severity** | Medium |
| **Root cause** | Without rate limiting, an attacker can issue thousands of requests per second to either enumerate data or degrade service. |

**Required fix (example using `express-rate-limit` or equivalent):**

```
POST /auth/login        → 10 requests / 15 min / IP
POST /auth/verify-otp  → 5 requests / 15 min / email
GET  /api/v1/tickets   → 60 requests / min / user
All other endpoints     → 120 requests / min / user
```

---

### VUL-08 — PII in Server Logs (Low)

| Field | Value |
|-------|-------|
| **OWASP** | A09 — Security Logging & Monitoring Failures |
| **Severity** | Low |
| **Root cause** | Logging entire request objects (e.g., `console.log(req.body)`) will write email addresses and mobile numbers to log files, creating an unintended PII data store. |

**Required fix — log only non-sensitive identifiers:**

```javascript
// BAD
logger.info('Login attempt', { body: req.body }); // logs email in plain text

// GOOD — SECURITY: PII masked in logs
logger.info('Login attempt', {
  email: maskEmail(req.body.email), // e.g., "r***.k***@techcorp.com"
  ip: req.ip
});
```

---

## 5. Authentication & Session Security

### JWT implementation requirements

| Requirement | Value | Rationale |
|-------------|-------|-----------|
| Algorithm | `HS256` (minimum) | Explicit algorithm prevents `alg: none` downgrade attack |
| Secret source | `process.env.JWT_SECRET` | Never in source code (VUL-02) |
| Secret length | ≥ 32 random characters | Brute-force resistance |
| Expiry | 15 minutes (sliding window) | BR-UM-09; short TTL limits stolen-token exposure |
| Sliding reset | Reset expiry on every successful API call | Required by spec |
| Payload contents | `{ employeeId, role, iat, exp }` | Minimum needed; no PII like email or mobile |
| `iss` / `aud` claims | Required | Prevents tokens issued by one service being accepted by another |

### OTP security (mock — capstone constraint)

- Rate limit: 5 failed attempts per email per 15-minute window → 429 (VUL-01).
- Log all failed OTP attempts with timestamp, masked email, and IP.
- OTP "session" (the state between `POST /auth/login` and `POST /auth/verify-otp`) must expire after **5 minutes**.
- **Known limitation**: mock OTP is fundamentally weak. Document this as a residual risk (see §13).

---

## 6. Authorization & Access Control

### Principles

- **Deny by default**: every route is locked behind `authMiddleware` + `roleGuard`. Public routes (`/auth/register`, `/auth/login`, `/auth/verify-otp`) are the explicit allowlist.
- **Ownership checks at the Service layer**: role checks (`roleGuard`) verify the type of user; ownership checks inside Services verify the specific resource belongs to that user.
- **Immutable fields**: `role` and `employeeId` are never read from request payloads (VUL-04).

### Required guard placement

```
POST   /auth/register       → public
POST   /auth/login          → public
POST   /auth/verify-otp     → public (rate-limited)

GET    /users/me            → authMiddleware (any role)
PATCH  /users/me            → authMiddleware (any role)

POST   /tickets             → authMiddleware + roleGuard([Employee])
GET    /tickets             → authMiddleware + ownership filter in service
GET    /tickets/:id         → authMiddleware + ownership check in service
PATCH  /tickets/:id/status  → authMiddleware + roleGuard([IT Agent]) + assignee check
DELETE /tickets/:id         → authMiddleware + delete-permission check in service

POST   /tickets/:id/assign  → authMiddleware + roleGuard([IT Admin])
POST   /tickets/:id/self-assign → authMiddleware + roleGuard([IT Agent])
POST   /tickets/:id/reassign    → authMiddleware + roleGuard([IT Agent]) + comment required

GET    /admin/dashboard     → authMiddleware + roleGuard([IT Admin])
```

---

## 7. Input Validation & Output Encoding

### Validation rules (Backend — allow-list approach)

| Field | Rule |
|-------|------|
| `employeeId` | Non-empty string, 1–50 chars, alphanumeric + hyphen only |
| `email` | RFC 5322 format; max 254 chars |
| `mobile` | Digits only; 10–15 chars (E.164 compatible) |
| `role` | Exactly one of: `Employee`, `IT Agent`, `IT Admin` (enum) |
| `otp` | Exactly 4 digits (string `\d{4}`) |
| `title` | 1–200 chars; strip leading/trailing whitespace |
| `description` | 1–2000 chars |
| `notes` | 0–500 chars; text only (no HTML) |
| `category` | Exactly one of: `Hardware`, `Software`, `Network`, `Access` |
| `priority` | Exactly one of: `P1`, `P2`, `P3` |
| `status` (in update) | Only the next valid state from the state machine |
| `resolution_note` | 1–2000 chars; required when `status = Resolved` |
| `reopen_reason` | 1–500 chars; required when reopening |

### SQL injection prevention

- **All** database queries must use parameterized statements or a query builder that generates them automatically.
- Raw string concatenation into SQL is forbidden — zero exceptions.

```javascript
// BAD — SQL injection risk
db.query(`SELECT * FROM users WHERE email = '${email}'`);

// GOOD — parameterized query
db.query('SELECT * FROM users WHERE email = ?', [email]);
```

### XSS prevention

- The Backend never renders HTML; it returns JSON only. This eliminates server-side XSS.
- The Frontend must encode all data received from the API before inserting it into the DOM. Use `textContent` / `innerText` instead of `innerHTML` for user-supplied strings.

---

## 8. Data Protection

### Data stored in SQLite

| Data | Classification | At-rest protection |
|------|---------------|-------------------|
| `users.email`, `users.mobile` | PII | SQLite file must not be world-readable. Set file permissions to `600` (owner read/write only). |
| `users.password` | N/A | No passwords stored — OTP auth only. |
| JWT secret | Credential | Stored in env var only, never in DB. |
| Ticket content | Internal / potentially sensitive | Protected by the same file permissions. |
| `audit_log` | Audit | Same file; rows must never be `DELETE`d or `UPDATE`d after insert. |

### Transport security

- All communication between the Browser and the Backend must use **HTTPS**, even in development (use a self-signed cert or a tunnelling tool).
- The Backend must **reject plain HTTP** requests (`HTTP → redirect to HTTPS`, or terminate them with `400`).

### JWT storage (Frontend)

| Option | Risk | Recommendation |
|--------|------|----------------|
| `localStorage` | Accessible by JS — XSS can steal it | Acceptable only if XSS is fully mitigated (no `innerHTML` with user data) |
| `sessionStorage` | Tab-scoped; cleared on close | Preferred for capstone |
| `httpOnly` cookie | Not accessible by JS — immune to XSS | Best practice; requires cookie config on the Backend |

**Capstone recommendation**: `sessionStorage` is acceptable given the internal, low-risk audience. Document as a residual risk.

---

## 9. Error Handling & Logging

### Logged events (mandatory)

Every event below must be written to the server-side log with: `timestamp`, `event_type`, `actor` (masked email or employeeId), `ip_address`, `result`.

| Event | Level |
|-------|-------|
| Successful login (OTP verified) | INFO |
| Failed OTP attempt | WARN |
| OTP brute-force lockout triggered | WARN |
| Invalid / expired JWT received | WARN |
| Role violation (`roleGuard` rejection) | WARN |
| Ownership violation (employee accessing another's ticket) | WARN |
| Ticket created | INFO |
| Ticket status changed | INFO |
| Ticket deleted | WARN |
| Unhandled exception | ERROR |

### Log format

```json
{
  "timestamp": "2026-06-28T14:30:00Z",
  "level": "WARN",
  "event_type": "otp_failure",
  "actor": "r***.k***@techcorp.com",
  "ip_address": "10.0.0.42",
  "attempt_count": 3,
  "result": "rejected"
}
```

### What must NOT appear in logs

- Full email addresses or mobile numbers (mask them).
- JWT tokens or OTP values.
- SQLite file paths or internal stack traces (write to log file only; never return in API response).
- Request bodies that contain PII.

---

## 10. API Security

### Required HTTP security headers (Backend must set on every response)

| Header | Value | Purpose |
|--------|-------|---------|
| `Content-Type` | `application/json; charset=utf-8` | Prevents MIME-type sniffing |
| `X-Content-Type-Options` | `nosniff` | Disables MIME sniffing in browsers |
| `X-Frame-Options` | `DENY` | Prevents clickjacking |
| `Cache-Control` | `no-store` | Prevents caching of authenticated API responses |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains` | Enforces HTTPS |

### API response consistency

- Success and error responses always follow the envelope defined in [API_SPECIFICATION.md](API_SPECIFICATION.md).
- Never include implementation details (`SQLite`, internal field names, stack traces) in error responses.
- 404 responses for resources the caller is not authorized to see must return `403 Forbidden`, not `404 Not Found` (to avoid confirming existence).

---

## 11. Dependency Management

### Before first deployment — scan all tiers

| Tier | Scan command (examples) |
|------|------------------------|
| Backend | `npm audit` → fix all `high` / `critical` findings before release |
| Frontend | `npm audit` (if Node-based) |
| Both | Run `OWASP Dependency-Check` or `Snyk` in CI |

### Rules

- No dependency with a known **Critical or High CVE** may be shipped.
- `devDependencies` must not be present in the production build/bundle.
- `.env` files, `node_modules/`, and the SQLite database file must all be in `.gitignore`.

### `.gitignore` minimum entries

```
.env
*.db
*.sqlite
node_modules/
dist/
build/
```

---

## 12. Security Code-Review Checklist

Use this checklist on every pull request that touches the Backend or Frontend tier.

```markdown
## DeskFlow — Security Code Review

### Authentication & Authorization
- [ ] All new routes have authMiddleware applied
- [ ] roleGuard is configured with the correct role(s) for each route
- [ ] Ownership checks (raised_by / assigned_to) are present in Service methods
- [ ] role and employeeId are never read from req.body in UserService.updateProfile()
- [ ] JWT verification rejects alg: none and uses explicit algorithm list
- [ ] JWT secret is loaded from process.env, startup aborts if unset

### Input Validation
- [ ] All request body fields validated against the allow-list table in §7
- [ ] Enum fields (category, priority, status, role) validated against exact values
- [ ] No raw SQL string concatenation in Repository layer
- [ ] Text fields have max-length enforcement before reaching the DB

### Error Handling & Logging
- [ ] No stack traces or SQLite errors returned in API responses
- [ ] All auth failures, role violations, and ownership violations are logged
- [ ] Log entries do not contain raw email, mobile, OTP, or JWT values
- [ ] Global errorHandler middleware is in place

### Data Protection
- [ ] JWT secret is in .env (never in source)
- [ ] .env is in .gitignore
- [ ] No sensitive data written to localStorage without documented justification
- [ ] SQLite file permission is 600 or equivalent

### API Security
- [ ] CORS origin is restricted to FRONTEND_ORIGIN env var (not *)
- [ ] Required HTTP security headers are set (Content-Type, X-Frame-Options, etc.)
- [ ] Rate limiting is applied to /auth/login and /auth/verify-otp

### Dependencies
- [ ] npm audit shows no high/critical vulnerabilities
- [ ] No new devDependency is included in the production bundle

### Reviewer: _______________
### Date: _______________
### Verdict: ✅ Approved | ⚠️ Approved with comments | ❌ Changes requested
```

---

## 13. Known Limitations & Residual Risks

These risks are accepted by design for the capstone. They must be fixed before any production deployment.

| ID | Risk | Severity | Reason accepted | Required fix before prod |
|----|------|:--------:|-----------------|--------------------------|
| RR-01 | Mock OTP — any 4-digit value is accepted | High | BR-UM-05 capstone constraint | Replace with a real OTP/email flow |
| RR-02 | JWT stored in `sessionStorage` (accessible to JS) | Medium | Simplifies capstone frontend | Move to `httpOnly` cookie |
| RR-03 | Plain HTTP allowed in local dev | Medium | Developer convenience | Enforce HTTPS in all environments |
| RR-04 | SQLite file has no column-level encryption | Medium | Out of scope for capstone | Encrypt PII columns (email, mobile) at rest using SQLCipher or equivalent |
| RR-05 | No automated SAST/DAST in CI pipeline | Medium | No CI/CD in capstone scope | Add `npm audit` + OWASP ZAP scan to CI |
| RR-06 | OTP brute-force window is rate-limited but not truly secure | High | Mock auth by design | Replace with real MFA |

---

## 14. Vulnerability Reporting & Patching SLA

### Reporting process (internal capstone)

1. File an issue in the project repository tagged `security`.
2. Assign severity using the table below.
3. Do not discuss vulnerability details in public Slack channels.

### Patching SLA

| Severity | CVSS range | Patch deadline |
|----------|-----------|---------------|
| Critical | 9.0–10.0 | Within 24 hours |
| High | 7.0–8.9 | Within 7 days |
| Medium | 4.0–6.9 | Within 30 days |
| Low | 0.1–3.9 | Next release cycle |

---

## Appendix — Source Document Map

| Document | Relevance to security |
|----------|-----------------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | 3-tier trust boundaries, component responsibilities |
| [API_SPECIFICATION.md](API_SPECIFICATION.md) | Endpoint contracts, error codes, auth headers |
| [BUSINESS_RULES.md](BUSINESS_RULES.md) | BR-UM-08 (immutable fields), BR-UM-09 (session expiry), BR-TC-10/11 (role-scoped actions) |
| [BRD.txt](BRD.txt) | NFR-02 (RBAC), NFR-04 (audit log), NFR-05 (unique ticket numbers) |
