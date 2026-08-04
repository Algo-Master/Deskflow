# DeskFlow — Business Rules Catalog
## Requirements Analysis & Business Rule Extraction

**Project**: DeskFlow — IT Helpdesk Ticket System  
**Domain**: IT Service Management (Internal Enterprise SaaS)  
**Version**: 1.1  
**Date**: June 28, 2026  
**Source BRD**: docs/BRD.txt  
**Analyzed By**: Requirements Analyzer Skill (requirements-analyzer v1.0)

---

## Requirements Summary

DeskFlow is an internal IT helpdesk ticketing system for TechCorp that replaces informal issue-reporting via WhatsApp and email. It provides employees with a self-service portal to raise and track IT tickets, gives IT agents a structured work queue with assignment capabilities, and gives IT admins full visibility through dashboards and SLA monitoring. The system covers the full ticket lifecycle — creation, assignment, resolution, and closure — and enforces SLA targets based on ticket priority. It is an internal capstone project with a defined out-of-scope boundary (no notifications, no file uploads, no AD integration).

---

## What's Well-Defined

- **Ticket lifecycle states** are clearly specified: Open → In Progress → Resolved → Closed, with unambiguous transitions and conditions.
- **SLA targets** are precise and measurable: P1 = 2h, P2 = 4h, P3 = 8h, calculated from creation timestamp in absolute time.
- **Role boundaries** are well-articulated: Employee/IT Agent/IT Admin each have clearly differentiated access and capabilities.
- **Out-of-scope items** are explicitly listed, preventing scope creep during development.

---

## Business Rules by Domain

### BR-UM: User Management Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-UM-01 | Structural | Employee ID must be unique across all users. Duplicate registration with the same Employee ID must be rejected. | FR-01 |
| BR-UM-02 | Structural | Email address must be unique across all users at both registration and profile update time. | FR-01, FR-03 |
| BR-UM-03 | Structural | Mobile number must conform to a valid format (defined by the system). | FR-01 |
| BR-UM-04 | Structural | Role must be one of exactly three values: `Employee`, `IT Agent`, `IT Admin`. No other values are permitted. | FR-01 |
| BR-UM-05 | Behavioral | OTP authentication is mocked. Any 4-digit numeric string (1000–9999) must be accepted as a valid OTP. | FR-02 |
| BR-UM-06 | Behavioral | Upon successful login, the user must be redirected to their role-specific view: Employee → My Tickets, IT Agent → Assigned Queue, IT Admin → Admin Dashboard. | FR-02 |
| BR-UM-07 | Structural | Only `name`, `mobile`, and `email` fields may be updated by a user on their own profile. | FR-03 |
| BR-UM-08 | Structural | `Employee ID` and `Role` are immutable after initial registration. They cannot be changed by any user including IT Admin. | FR-03 |
| BR-UM-09 | Behavioral | User sessions expire after **15 minutes of inactivity**. Upon expiry the session is invalidated and the user must be redirected to the login page to re-authenticate. Concurrent sessions are not restricted. | GAP-04 (Resolved) |

---

### BR-TC: Ticket Creation Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-TC-01 | Structural | Every new ticket must be automatically assigned a unique, sequential ticket number in the format `TKT-XXXX` (e.g., TKT-0001, TKT-0002). | FR-05, NFR-05 |
| BR-TC-02 | Structural | Ticket numbers must never be reused, even if the original ticket is deleted. | NFR-05 |
| BR-TC-03 | Structural | Ticket `Category` must be one of: `Hardware`, `Software`, `Network`, `Access`. | FR-04 |
| BR-TC-04 | Structural | Ticket `Priority` must be one of: `P1`, `P2`, `P3`. | FR-04 |
| BR-TC-05 | Behavioral | Priority is set by the employee at the time of creation. The system does not auto-classify priority. | Assumption |
| BR-TC-06 | Behavioral | A newly created ticket always starts with status `Open`. | FR-04, FR-13 |
| BR-TC-07 | Behavioral | A newly created ticket is always unassigned at creation. No agent is pre-assigned. | FR-09 |
| BR-TC-08 | Temporal | The SLA clock starts at the exact timestamp when the ticket is created (persisted `created_at`). | FR-19 |
| BR-TC-09 | Structural | Additional context (notes) is optional and text-only. File uploads are strictly prohibited. | FR-06, Out of Scope |
| BR-TC-10 | Access | Only users with the `Employee` role can create new tickets. IT Agents and IT Admins cannot raise tickets on behalf of employees. | FR-04 |
| BR-TC-11 | Access | Employees can only comment on tickets they themselves raised, and only when the ticket status is **exactly `Open`**. Commenting is blocked on `In Progress`, `Resolved`, and `Closed` tickets. | FR-08, AMB-02 (Resolved) |

---

### BR-TA: Ticket Assignment Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-TA-01 | Access | Only `IT Admin` can assign a ticket to a specific IT Agent. Employees and IT Agents cannot do admin-directed assignments. | FR-09 |
| BR-TA-02 | Access | `IT Agent` can self-assign any ticket that is currently unassigned. | FR-11 |
| BR-TA-03 | Structural | A ticket can only have one assigned agent at any time. Assigning a new agent replaces the previous assignment. | FR-09, FR-12 |
| BR-TA-04 | Behavioral | When an IT Agent reassigns a ticket to another agent, a comment explaining the reason is mandatory. Reassignment without a comment must be rejected. | FR-12 |
| BR-TA-05 | Temporal | Any ticket that remains unassigned for more than 30 continuous minutes must be flagged on the IT Admin dashboard with a visual warning. | FR-10 |
| BR-TA-06 | Behavioral | The unassigned flag is removed immediately when the ticket is assigned (by admin or self-assignment). | FR-10 |
| BR-TA-07 | Audit | All assignment actions (admin assignment, self-assignment, reassignment) must be recorded in the audit log with: timestamp, actor, assignee, and reason (if reassignment). | NFR-04 |

---

### BR-TR: Ticket Resolution Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-TR-01 | Behavioral | The ticket status workflow is strictly sequential and unidirectional: `Open` → `In Progress` → `Resolved`. Skipping steps (e.g., Open → Resolved directly) is not allowed. | FR-13 |
| BR-TR-02 | Behavioral | Only the `IT Agent` currently assigned to the ticket may update its status. | FR-13 |
| BR-TR-03 | Validation | When an IT Agent marks a ticket as `Resolved`, a `Resolution Note` field must be filled in. An empty or missing resolution note must block the state transition. | FR-14 |
| BR-TR-04 | Temporal | The employee who raised the ticket may reopen it from `Resolved` status only within 24 hours of the resolution timestamp. | FR-16 |
| BR-TR-05 | Validation | When reopening a resolved ticket, the employee must provide a non-empty reopen reason. Reopening without a reason must be rejected. | FR-16 |
| BR-TR-06 | Behavioral | A reopened ticket returns to `Open` status and becomes available in the queue. | FR-16 |
| BR-TR-07 | Temporal | If a resolved ticket is NOT reopened within 24 hours of the resolution timestamp, the system must automatically transition its status to `Closed`. | FR-16 |
| BR-TR-08 | Structural | A `Closed` ticket cannot be reopened under any circumstances. The `Reopen` action must be completely hidden or disabled for closed tickets. | FR-16 |
| BR-TR-09 | Access | Only `IT Admin` or the `Employee` who originally raised the ticket may permanently delete it. `IT Agents` have no delete permission. | FR-17 |
| BR-TR-10 | Audit | All ticket status changes must be recorded in an immutable audit log with: timestamp, user who triggered the change, previous status, and new status. | NFR-04 |

---

### BR-SLA: SLA Tracking Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-SLA-01 | Temporal | SLA target for `P1` tickets is **2 hours** from creation timestamp. | FR-18 |
| BR-SLA-02 | Temporal | SLA target for `P2` tickets is **4 hours** from creation timestamp. | FR-18 |
| BR-SLA-03 | Temporal | SLA target for `P3` tickets is **8 hours** from creation timestamp. | FR-18 |
| BR-SLA-04 | Temporal | SLA is calculated in absolute wall-clock time. Business hours are NOT used in this calculation. | Assumption |
| BR-SLA-05 | Behavioral | The SLA breach check must run at a minimum frequency of every **5 minutes**. An on-demand recalculation is also acceptable. | NFR-03 |
| BR-SLA-06 | Behavioral | When a ticket's elapsed time (from `created_at`) exceeds its SLA target and the ticket is not yet `Resolved`, it must be flagged as `SLA Breached`. | FR-20 |
| BR-SLA-07 | Behavioral | The `SLA Breached` flag is **permanent**. Even if the ticket is later resolved, the breach flag remains as a historical record. | FR-20, FR-21 |
| BR-SLA-08 | Behavioral | The SLA clock stops when the ticket is marked as `Resolved`. A ticket cannot breach SLA after resolution. | FR-18, FR-19 |

---

### BR-RD: Reports & Dashboard Rules

| Rule ID | Category | Rule | Source |
|---------|----------|------|--------|
| BR-RD-01 | Access | `Employee` role can only see tickets they personally raised. Viewing another employee's tickets must be blocked at both UI and API level. | NFR-02 |
| BR-RD-02 | Access | `IT Agent` role can only see tickets assigned to them. They should also see unassigned tickets in a separate queue for self-assignment. | NFR-02, FR-23 |
| BR-RD-03 | Access | `IT Admin` role can see all tickets regardless of status, assignment, or owner. | NFR-02 |
| BR-RD-04 | Derivation | The "Resolved Today" metric on the IT Admin dashboard counts tickets whose `resolved_at` timestamp falls within the **current calendar day** (midnight to midnight in the server's timezone). | FR-22 |
| BR-RD-05 | Derivation | The weekly summary report covers a fixed window of **Monday 00:00 to Sunday 23:59**. | FR-24 |
| BR-RD-06 | Derivation | Average resolution time in the weekly report is calculated only for tickets that reached `Resolved` status within the report period. Unresolved tickets are excluded. | FR-24 |
| BR-RD-07 | Structural | Report export to file (PDF, CSV, Excel, etc.) is out of scope. All reports are dashboard-view only. | FR-24, Out of Scope |
| BR-RD-08 | Performance | Any ticket list view (employee, agent, or admin) must load within **1 second**. | NFR-01 |

---

## Critical Gaps — Must Address Before Development

> These are missing requirements that will block development or cause rework if not resolved. Identified using the requirements-analyzer skill framework.

---

**GAP-01 — Ticket Reopen: Which Agent Gets the Ticket?**
- **What's Missing**: FR-16 says the employee can reopen a ticket, but there is no rule about what happens to the assignment. Does the ticket go back to the same IT Agent? Does it become unassigned? Can the agent who resolved it refuse the reopen?
- **Impact**: Developers cannot implement the reopen flow without knowing the expected assignment state.
- **Suggested Rule**: *When a ticket is reopened, it returns to `Open` status and remains assigned to the last assigned IT Agent. If that agent no longer exists, the ticket becomes unassigned.*

---

**GAP-02 — Concurrent Self-Assignment Race Condition**
- **What's Missing**: FR-11 allows IT Agents to self-assign unassigned tickets. There is no rule about what happens if two agents attempt to self-assign the same ticket at the same moment.
- **Impact**: Without a locking mechanism, the same ticket could appear in two agents' queues simultaneously, leading to duplicate work.
- **Suggested Rule**: *Self-assignment must be atomic. The first agent to commit the assignment wins. The second agent should receive an error: "This ticket has just been assigned to another agent."*

---

**GAP-03 — Can Employees Delete Tickets in Any Status?**
- **What's Missing**: FR-17 says "Employee can permanently delete a ticket" but sets no restriction on which status the ticket must be in. Can an employee delete a ticket that is `In Progress` or `Resolved`?
- **Impact**: Allowing deletion of active tickets could destroy work-in-progress and corrupt SLA tracking records.
- **Suggested Rule**: *Employees may only delete tickets with status `Open` or `Closed`. Tickets that are `In Progress` or `Resolved` cannot be deleted by the employee; only IT Admin can delete those.*

---

**GAP-04 — Session Management and Logout** ✅ RESOLVED
- **Decision**: User sessions expire after **15 minutes of inactivity**. Upon expiry, the session token is invalidated server-side and the user is redirected to the login page. Concurrent sessions from different browsers/devices are permitted.
- **Rule Added**: BR-UM-09
- **Impact on Development**: Implement a sliding inactivity timer (reset on any API call). Token TTL = 15 minutes. Backend must validate token expiry on every protected request and return `401 Unauthorized` for expired sessions.

---

**GAP-05 — IT Agent Comment Permissions**
- **What's Missing**: FR-08 defines employee commenting. There is no requirement for IT Agents to add comments or notes to tickets during work (e.g., progress updates, requests for more info from the employee).
- **Impact**: IT Agents working on tickets have no way to communicate progress in-system. This will likely be raised as a defect post-launch.
- **Suggested Rule**: *IT Agents should be able to add internal work notes/comments to any ticket assigned to them.*

---

**GAP-06 — Who Triggers Auto-Close After 24 Hours?**
- **What's Missing**: FR-16 states tickets auto-close after 24 hours, but there is no requirement for a background job or scheduler to handle this. NFR-03 mentions a background job for SLA, but auto-close is a separate concern.
- **Impact**: Without explicitly assigning auto-close responsibility, it may be missed or inconsistently implemented (e.g., only triggered on page load rather than reliably in the background).
- **Suggested Rule**: *A background process (the same SLA job or a separate scheduler) must check for resolved tickets where `resolved_at + 24h < now()` and transition them to `Closed`. This check should run at a minimum frequency consistent with NFR-03 (every 5 minutes).*

---

## Ambiguities — Need Clarification

---

**AMB-01 — "Employee" in FR-03 — Does It Mean All Roles?**
- **Requirement**: *"Employee can update their profile (name, mobile, email only)"*
- **Possible Interpretations**:
  1. Only users with the `Employee` role can update their profile.
  2. All users (Employee, IT Agent, IT Admin) can update their own profile details.
- **Clarifying Question**: Can IT Agents and IT Admins also edit their own name, mobile, and email? Or is profile editing restricted to the Employee role only?
- **Recommended Default**: All roles can update their own profile (name, mobile, email), since IT Agents and IT Admins also need to keep contact details current.

---

**AMB-02 — “Open Ticket” in FR-08 — Status=Open or Any Non-Closed?** ✅ RESOLVED
- **Requirement**: *"Employee can add a comment to their own open ticket"*
- **Decision**: Employee commenting is restricted to tickets with status **exactly `Open`**. Once an agent moves a ticket to `In Progress`, the employee can no longer add comments.
- **Rule Updated**: BR-TC-11
- **Impact on Development**: Comment input must be conditionally rendered/enabled based on `ticket.status === 'Open'` only. Attempting to POST a comment on a non-Open ticket via the API must return `403 Forbidden`.

---

**AMB-03 — 24-Hour Reopen Window Start Point**
- **Requirement**: *"Employee can reopen a resolved ticket within 24 hours"*
- **Possible Interpretations**:
  1. 24 hours from the timestamp the ticket was marked `Resolved`.
  2. 24 hours from when the employee first viewed the resolved ticket.
- **Clarifying Question**: Does the 24-hour clock start when the agent marks the ticket resolved, or when the employee opens and reads the resolution?
- **Recommended Default**: 24 hours from the `resolved_at` timestamp (when the agent marks it resolved). This is simpler and more auditable.

---

**AMB-04 — Employee Delete: Own Tickets Only or Any?**
- **Requirement**: *"Only IT Admin/Employee can permanently delete a ticket"*
- **Possible Interpretations**:
  1. An Employee can delete any ticket in the system.
  2. An Employee can only delete tickets they personally raised.
- **Clarifying Question**: Can an Employee delete another employee's ticket, or only their own?
- **Recommended Default**: An Employee can only delete tickets they raised. IT Admin can delete any ticket.

---

**AMB-05 — "Resolved Today" Timezone**
- **Requirement**: *"IT Admin dashboard shows: resolved today"*
- **Possible Interpretations**:
  1. "Today" is based on server/UTC time.
  2. "Today" is based on the admin user's local timezone.
- **Clarifying Question**: Should "Resolved Today" be calculated in UTC or in the organization's local timezone?
- **Recommended Default**: Use a single configured server timezone (e.g., IST for TechCorp) consistently across all date calculations.

---

## Conflicts & Contradictions

---

**CONFLICT-01 — FR-03 vs. BR-UM-02 (Email Update & Uniqueness)**
- **FR-03** allows email to be updated.
- **FR-01** requires emails to be unique at registration.
- **Conflict**: FR-03 does not explicitly state that the uniqueness constraint also applies during profile update. Without explicit enforcement, a user could update their email to match another user's email.
- **Resolution**: Uniqueness check on email must be applied at both registration (FR-01) and profile update (FR-03).

---

**CONFLICT-02 — FR-08 (Comment on "Open Ticket") vs. Status Terminology** ✅ RESOLVED
- **FR-08** uses the term "open ticket" to mean a ticket the employee can comment on.
- **FR-13** defines `Open` as a specific status distinct from `In Progress` and `Resolved`.
- **Resolution (per AMB-02 decision)**: "Open ticket" in FR-08 is interpreted as status = `Open` strictly. Employee commenting is disabled once status transitions to `In Progress`. Rule BR-TC-11 has been updated accordingly.

---

**CONFLICT-03 — FR-17 (Employee Delete) vs. Data Integrity During Active Work**
- **FR-17** grants employees the ability to permanently delete tickets.
- **FR-13/FR-14** show that tickets can be in `In Progress` or `Resolved` state with agent work recorded.
- **Conflict**: An employee could delete a ticket that an agent is actively working on, destroying work-in-progress and corrupting SLA data.
- **Resolution**: Restrict employee deletion to `Open` or `Closed` status only (see GAP-03).

---

## Missing Edge Cases & Scenarios

| # | Scenario | Module | Impact if Not Handled |
|---|----------|--------|----------------------|
| EC-01 | What happens when two agents attempt to self-assign the same ticket simultaneously? | Assignment | Duplicate assignment, confused queue state |
| EC-02 | What happens to a ticket assigned to an IT Agent who is later removed/deactivated from the system? | Assignment | Ticket becomes unreachable; agent deactivation is not in scope but should be handled defensively |
| EC-03 | What if the SLA background job fails to run for an extended period? | SLA | Breached tickets go unflagged; SLA reporting becomes inaccurate |
| EC-04 | Can an IT Admin assign a ticket to themselves (i.e., act as agent)? | Assignment | Role boundary question — is IT Admin also an IT Agent? |
| EC-05 | What is the maximum number of tickets that can be displayed without pagination? | Performance | NFR-01 (1-second load) may be violated with large datasets |
| EC-06 | What happens if an employee creates a ticket and then tries to delete it while it's `In Progress`? | Resolution | Active work destroyed; agent unaware |
| EC-07 | What is the maximum length of ticket title, description, resolution note, and comments? | Data Validation | No character limits defined; could cause DB overflow or poor UX |
| EC-08 | What if the same user is logged in on two different sessions and both perform conflicting actions? | Session | Race condition on ticket status or assignment |
| EC-09 | Can a ticket priority be changed after creation? | Ticket Creation | BRD does not mention priority editing; if allowed it would affect SLA calculation |
| EC-10 | What is the behavior when "weekly report" is viewed on a Monday (only 1 day into the week)? | Dashboard | Edge case for empty or near-empty report periods |

---

## Completeness Scorecard

| Dimension | Score | Note |
|-----------|-------|------|
| Functional Completeness | 4/5 | Core flows are well-covered; remaining gaps are in agent comments and post-reopen assignment |
| Non-Functional Coverage | 4/5 | Performance (1s load), audit logging, and session expiry (15 min) now specified; input sanitization and scalability NFRs still absent |
| Edge Case Coverage | 2/5 | Concurrent access, data limits, and failure modes are not addressed |
| Testability | 5/5 | All FRs now have unambiguous acceptance criteria; AMB-02 resolved, comment rule is explicit |
| Clarity | 4/5 | Language is clear; "open ticket" ambiguity resolved; "Employee" scope in FR-03 still open |

**Overall Readiness: 3.8/5** — Core development can begin on Modules 1–4. GAP-01, GAP-03, and GAP-06 should be confirmed before finalizing Module 4 implementation.

---

## Master Business Rules Quick Reference

A complete numbered list for developer and QA use:

| Rule ID | Domain | Type | Summary |
|---------|--------|------|---------|
| BR-UM-01 | User Management | Structural | Employee ID is unique; duplicate registration blocked |
| BR-UM-02 | User Management | Structural | Email is unique at both registration and profile update |
| BR-UM-03 | User Management | Structural | Mobile number must be in valid format |
| BR-UM-04 | User Management | Structural | Role must be: Employee, IT Agent, or IT Admin only |
| BR-UM-05 | User Management | Behavioral | Any 4-digit number is a valid mock OTP |
| BR-UM-06 | User Management | Behavioral | Post-login redirect is role-based |
| BR-UM-07 | User Management | Structural | Profile update limited to: name, mobile, email |
| BR-UM-08 | User Management | Structural | Employee ID and Role are immutable after registration |
| BR-UM-09 | User Management | Behavioral | Session expires after 15 minutes of inactivity; user redirected to login |
| BR-TC-01 | Ticket Creation | Structural | Ticket numbers: TKT-XXXX format, unique, sequential |
| BR-TC-02 | Ticket Creation | Structural | Ticket numbers are never reused after deletion |
| BR-TC-03 | Ticket Creation | Structural | Category: Hardware / Software / Network / Access |
| BR-TC-04 | Ticket Creation | Structural | Priority: P1 / P2 / P3 |
| BR-TC-05 | Ticket Creation | Behavioral | Priority is employee-set; no auto-classification |
| BR-TC-06 | Ticket Creation | Behavioral | New ticket always starts as `Open` |
| BR-TC-07 | Ticket Creation | Behavioral | New ticket always starts unassigned |
| BR-TC-08 | Ticket Creation | Temporal | SLA clock starts at `created_at` timestamp |
| BR-TC-09 | Ticket Creation | Structural | Notes are optional, text-only; no file uploads |
| BR-TC-10 | Ticket Creation | Access | Only Employees can create tickets |
| BR-TC-11 | Ticket Creation | Access | Employee can comment only on own tickets with status = `Open` strictly |
| BR-TA-01 | Ticket Assignment | Access | Only IT Admin can assign tickets to specific agents |
| BR-TA-02 | Ticket Assignment | Access | IT Agent can self-assign unassigned tickets |
| BR-TA-03 | Ticket Assignment | Structural | One ticket = one assigned agent at any time |
| BR-TA-04 | Ticket Assignment | Validation | Reassignment requires a mandatory comment |
| BR-TA-05 | Ticket Assignment | Temporal | Unassigned for >30 minutes = admin dashboard flag |
| BR-TA-06 | Ticket Assignment | Behavioral | Assignment removes the unassigned flag immediately |
| BR-TA-07 | Ticket Assignment | Audit | All assignment actions are logged |
| BR-TR-01 | Ticket Resolution | Behavioral | Status workflow: Open → In Progress → Resolved (sequential, no skipping) |
| BR-TR-02 | Ticket Resolution | Behavioral | Only the assigned IT Agent can change ticket status |
| BR-TR-03 | Ticket Resolution | Validation | Resolution note is mandatory when marking Resolved |
| BR-TR-04 | Ticket Resolution | Temporal | Reopen only allowed within 24 hours of resolution |
| BR-TR-05 | Ticket Resolution | Validation | Reopen reason is mandatory |
| BR-TR-06 | Ticket Resolution | Behavioral | Reopened ticket returns to `Open` status |
| BR-TR-07 | Ticket Resolution | Temporal | Auto-close after 24 hours of no reopen |
| BR-TR-08 | Ticket Resolution | Structural | Closed tickets cannot be reopened |
| BR-TR-09 | Ticket Resolution | Access | Only IT Admin or ticket-owner Employee can delete |
| BR-TR-10 | Ticket Resolution | Audit | All status changes are immutably audit-logged |
| BR-SLA-01 | SLA Tracking | Temporal | P1 SLA target = 2 hours |
| BR-SLA-02 | SLA Tracking | Temporal | P2 SLA target = 4 hours |
| BR-SLA-03 | SLA Tracking | Temporal | P3 SLA target = 8 hours |
| BR-SLA-04 | SLA Tracking | Temporal | SLA uses absolute wall-clock time, not business hours |
| BR-SLA-05 | SLA Tracking | Behavioral | SLA breach check runs every 5 minutes minimum |
| BR-SLA-06 | SLA Tracking | Behavioral | Unresolved ticket past SLA target = `SLA Breached` flag |
| BR-SLA-07 | SLA Tracking | Behavioral | `SLA Breached` flag is permanent even after resolution |
| BR-SLA-08 | SLA Tracking | Behavioral | SLA clock stops when ticket is marked `Resolved` |
| BR-RD-01 | Dashboard | Access | Employee sees only own tickets |
| BR-RD-02 | Dashboard | Access | IT Agent sees assigned queue + unassigned queue |
| BR-RD-03 | Dashboard | Access | IT Admin sees all tickets |
| BR-RD-04 | Dashboard | Derivation | "Resolved Today" = resolved within current calendar day |
| BR-RD-05 | Dashboard | Derivation | Weekly report = Monday 00:00 to Sunday 23:59 |
| BR-RD-06 | Dashboard | Derivation | Avg resolution time = resolved tickets only, current period |
| BR-RD-07 | Dashboard | Structural | No file export; reports are dashboard-view only |
| BR-RD-08 | Dashboard | Performance | All ticket lists must load within 1 second |

---

## Recommended Next Steps (Prioritized)

1. **Resolve GAP-01** — Define which agent "owns" a reopened ticket before implementing Module 4
2. **Resolve GAP-03** — Define which statuses allow employee-initiated deletion; update FR-17
3. **Resolve AMB-04** — Confirm Employee delete scope (own tickets only); update FR-17
4. **Resolve GAP-06** — Add explicit requirement for an auto-close background job as a separate concern from the SLA job
5. **Resolve GAP-02** — Add concurrency handling rule for simultaneous self-assignment (optimistic locking or similar)
6. **Add character limits** — Define max lengths for: ticket title, description, resolution note, comments, and additional notes
7. **Resolve AMB-05** — Confirm timezone for all date/time calculations ("Resolved Today", weekly report, SLA)
8. **Proceed to technical spec** — Once gaps 1–4 are resolved, these rules are ready to be handed to the development team for implementation planning

> **Already Resolved**: GAP-04 (session expiry = 15 min ✅), AMB-02 (employee commenting = status `Open` only ✅), CONFLICT-02 (closed per AMB-02 ✅).

---

*Analysis performed using the `requirements-analyzer` skill. Next suggested skill: `generate-tech-spec` — to create a technical design based on these validated rules.*
