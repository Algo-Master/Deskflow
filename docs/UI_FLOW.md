# DeskFlow — UI Flow Documentation

**Project**: DeskFlow — IT Helpdesk Ticket System  
**Version**: 1.0  
**Date**: June 28, 2026

---

## Table of Contents

1. [Application Structure Overview](#1-application-structure-overview)
2. [Auth Flow (Public — All Users)](#2-auth-flow-public--all-users)
3. [Employee Flow](#3-employee-flow)
4. [IT Agent Flow](#4-it-agent-flow)
5. [IT Admin Flow](#5-it-admin-flow)
6. [Shared Components](#6-shared-components)
7. [Complete Page Inventory](#7-complete-page-inventory)

---

## 1. Application Structure Overview

```
DeskFlow
│
├── PUBLIC (No auth required)
│   ├── /register          → Register page
│   └── /login             → Login — Email + OTP on one page
│
├── EMPLOYEE (role: Employee)
│   ├── /tickets           → My Tickets (landing page)
│   ├── /tickets/new       → Create Ticket
│   └── /tickets/:id       → Ticket Detail (read + comment + reopen)
│
├── IT AGENT (role: IT Agent)
│   ├── /agent/queue       → My Assigned Queue (landing page)
│   ├── /agent/unassigned  → Unassigned Tickets Pool
│   └── /tickets/:id       → Ticket Work View (update + reassign)
│
├── IT ADMIN (role: IT Admin)
│   ├── /admin/dashboard   → Admin Dashboard (landing page)
│   ├── /admin/tickets     → All Tickets (filtered list)
│   └── /tickets/:id       → Ticket Detail — Admin View (assign + delete)
│
└── SHARED (all authenticated roles)
    └── /profile           → My Profile (view + edit)
```

**Post-login redirect by role:**

| Role | Lands on |
|------|----------|
| Employee | `/tickets` |
| IT Agent | `/agent/queue` |
| IT Admin | `/admin/dashboard` |

---

## 2. Auth Flow (Public — All Users)

### Pages in this flow

```
/register ──────────────────────────────────────────────────────────
│  Form: Employee ID, Name, Email, Mobile, Role (dropdown)          │
│  Submit → POST /auth/register                                      │
│                                                                    │
│  ✅ Success → redirect to /login  (with "Registration successful"  │
│               toast)                                               │
│  ❌ Duplicate Employee ID → inline error on Employee ID field      │
│  ❌ Duplicate Email → inline error on Email field                  │
│  ❌ Invalid fields → inline field-level errors                     │
└────────────────────────────────────────────────────────────────────

/login ──────────────────────────────────────────────────────────────
│  Email row:                                                        │
│  [ email address ________________________________ ] [Generate OTP] │
│                                                                    │
│  [Generate OTP] → POST /auth/login                                 │
│  ✅ Email found  → OTP input box appears below the email row       │
│  ❌ Email not found → inline error below email field:              │
│     "Email not found. Please register first"                       │
│                                                                    │
│  OTP row (revealed after Generate OTP succeeds):                   │
│  [ _ _ _ _ ]  (4-digit input)                                      │
│  ⓘ "Enter any 4-digit number (demo mode)"                         │
│  [Login]                                                           │
│                                                                    │
│  [Login] → POST /auth/verify-otp                                   │
│  ✅ Success → stores JWT → role-based redirect:                    │
│       Employee  → /tickets                                         │
│       IT Agent  → /agent/queue                                     │
│       IT Admin  → /admin/dashboard                                 │
│  ❌ Invalid OTP → inline error below OTP field: "Invalid OTP"      │
│                                                                    │
│  Link: "Don't have an account? Register" → /register              │
└────────────────────────────────────────────────────────────────────
```

### Auth Flow Diagram

```
Start
  │
  ▼
/register ──────────────────────────── ▶  /login
  │  (fill: empId, name, email,               │
  │   mobile, role)                           │  1. Enter email + click [Generate OTP]
  │  [error: duplicate / invalid]             │  2. OTP box revealed below email
  │                                           │  3. Enter OTP + click [Login]
  ▼                                           │
/login  ◀───────────────────────────────────-┘
  │
  ├─────────────────────────────────────────────────────────────────────┐
  ▼                               ▼                                     ▼
/tickets                    /agent/queue                        /admin/dashboard
(Employee)                  (IT Agent)                          (IT Admin)
```

---

## 3. Employee Flow

### Landing Page: My Tickets (`/tickets`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Tickets | Profile | Logout          │
├─────────────────────────────────────────────────────────────────┤
│  PAGE: My Tickets                                                │
│                                                                  │
│  [+ Create Ticket]  (button, top right)                         │
│                                                                  │
│  FILTERS: Status (All | Open | In Progress | Resolved | Closed) │
│                                                                  │
│  TICKET LIST (cards or table):                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ TKT-0001 | Laptop screen flickering | Hardware | P2 | Open │ │
│  │ Created: 28 Jun 2026  │  Assigned: Pending                  │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────────────────────────┐│
│  │ TKT-0002 | Can't access VPN | Network | P1 | In Progress   ││
│  └──────────────────────────────────────────────────────────────┘│
│                                                                  │
│  Empty state: "You haven't raised any tickets yet.               │
│               Click 'Create Ticket' to get started."            │
└─────────────────────────────────────────────────────────────────┘

Navigation from this page:
  [+ Create Ticket] ──────────────────────────────────── → /tickets/new
  Click any ticket row ───────────────────────────────── → /tickets/:id
  Profile (nav) ─────────────────────────────────────── → /profile
  Logout ──────────────────────────────────────────────  → /login (clears token)
```

---

### Create Ticket (`/tickets/new`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Tickets | Profile | Logout          │
├─────────────────────────────────────────────────────────────────┤
│  PAGE: Create New Ticket                                         │
│                                                                  │
│  Title *          [______________________________________]       │
│  Description *    [______________________________________]       │
│                   [______________________________________]       │
│                   [______________________________________]       │
│  Category *       [ Hardware ▼ ]                                │
│  Priority *       [ P2      ▼ ]                                 │
│  Additional Notes [______________________________________]       │
│                   (optional, text only)                          │
│                                                                  │
│  [Cancel]   [Submit Ticket]                                     │
└─────────────────────────────────────────────────────────────────┘

Navigation from this page:
  [Submit Ticket] → POST /tickets
      ✅ Success  ──────────────────────────────────────── → /tickets
                    (with "Ticket TKT-XXXX created" toast)
      ❌ Error    ─────────────────────────────── stays on page with error

  [Cancel] ────────────────────────────────────────────── → /tickets
```

---

### Ticket Detail — Employee View (`/tickets/:id`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Tickets | Profile | Logout          │
├─────────────────────────────────────────────────────────────────┤
│  ← Back to My Tickets                                           │
│                                                                  │
│  TKT-0001 — Laptop screen flickering              [P2] [Open]   │
│  Category: Hardware  |  Created: 28 Jun 2026 2:30 PM             │
│                                                                  │
│  ── STATUS TRACKER (read-only progress bar) ─────────────────   │
│  [● Open] ──── [○ In Progress] ──── [○ Resolved] ──── [○ Closed]│
│    ✓ 2:30 PM                                                     │
│                                                                  │
│  ── DESCRIPTION ─────────────────────────────────────────────   │
│  My laptop screen flickers when connected to the dock.           │
│                                                                  │
│  ── NOTES ───────────────────────────────────────────────────   │
│  Started after the latest Windows update                         │
│                                                                  │
│  ── ASSIGNED TO ─────────────────────────────────────────────   │
│  Pending Assignment                                              │
│                                                                  │
│  ── RESOLUTION ──────────────────────────────────────────────   │
│  (shown only when status = Resolved or Closed)                   │
│  Replaced the docking station cable.                             │
│  Resolved by: Amit Shah on 28 Jun 2026 4:15 PM                   │
│                                                                  │
│  ── COMMENTS ────────────────────────────────────────────────   │
│  No comments yet.                                                │
│                                                                  │
│  ── ADD COMMENT ─────────────────────────────────────────────   │
│  (shown ONLY when status = Open)                                 │
│  [________________________________________]                      │
│  [Add Comment]                                                   │
│                                                                  │
│  ── ACTIONS ─────────────────────────────────────────────────   │
│  [Reopen Ticket]  ← shown ONLY when status=Resolved AND          │
│                     within 24h of resolution                     │
│  [Delete Ticket]  ← shown for own tickets                        │
└─────────────────────────────────────────────────────────────────┘

Navigation / Actions from this page:
  ← Back ──────────────────────────────────────────────── → /tickets
  [Add Comment] → POST /tickets/:id/comments
      ✅ Comment appears in list; input clears
      ❌ Empty comment → inline error

  [Reopen Ticket] → opens inline form: "Reason for reopening *"
      [Confirm Reopen] → POST /tickets/:id/reopen
          ✅ Status reverts to Open; tracker updates
          ❌ Past 24h → error toast "Reopen window has expired"

  [Delete Ticket] → confirmation modal:
      "Delete TKT-0001 permanently? This cannot be undone."
      [Confirm Delete] → DELETE /tickets/:id
          ✅ ─────────────────────────────────────────── → /tickets
          ❌ Forbidden ─────────────────────────── error toast
```

---

### Employee Flow Diagram

```
/login ──(Employee)──▶ /tickets (My Tickets — landing)
                            │
          ┌─────────────────┼─────────────────────┐
          ▼                 ▼                      ▼
    /tickets/new     /tickets/:id             /profile
    (Create)          (Detail View)           (Edit Profile)
          │                 │
          │         ┌───────┴──────────────────────────────┐
          │         │  Add Comment (inline, status=Open)   │
          │         │  Reopen (inline, status=Resolved)    │
          │         │  Delete (modal confirm)              │
          │         └───────────────────────────────────────┘
          │
          ▼
    /tickets (on success)
```

---

## 4. IT Agent Flow

### Landing Page: My Queue (`/agent/queue`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Queue | Unassigned | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  PAGE: My Assigned Tickets                                       │
│                                                                  │
│  ── OPEN (2) ────────────────────────────────────────────────   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ TKT-0012 | Cannot access shared drive | Access | P2      │   │
│  │ Assigned to you on 28 Jun 10:00 AM                        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ── IN PROGRESS (1) ─────────────────────────────────────────   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ TKT-0008 | Email client crashing | Software | P1 🔴 SLA  │   │
│  │ Started: 28 Jun 9:00 AM                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ── RESOLVED (0) ────────────────────────────────────────────   │
│  No resolved tickets yet.                                        │
└─────────────────────────────────────────────────────────────────┘

Navigation from this page:
  Click any ticket ────────────────────────────────────── → /tickets/:id
  Unassigned (nav) ───────────────────────────────────── → /agent/unassigned
  Profile (nav) ─────────────────────────────────────── → /profile
  Logout ──────────────────────────────────────────────  → /login
```

---

### Unassigned Tickets Pool (`/agent/unassigned`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Queue | Unassigned | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  PAGE: Unassigned Tickets                                        │
│                                                                  │
│  FILTERS: Category | Priority                                   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ TKT-0045 | VPN not connecting | Network | P1             │   │
│  │ ⚠ Unassigned for 47 min         [Assign to Me]          │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ TKT-0046 | Printer offline | Hardware | P3               │   │
│  │ Unassigned for 12 min           [Assign to Me]          │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  Empty state: "No unassigned tickets — great work, team!"        │
└─────────────────────────────────────────────────────────────────┘

Navigation / Actions from this page:
  [Assign to Me] → PATCH /tickets/:id/assign {}
      ✅ Ticket disappears from this list;
         "TKT-XXXX assigned to you" toast ────────────── → ticket visible in /agent/queue
      ❌ Already taken → toast "Ticket just assigned to another agent"

  Click ticket row ────────────────────────────────────── → /tickets/:id (read view)
  My Queue (nav) ─────────────────────────────────────── → /agent/queue
```

---

### Ticket Work View — Agent (`/tickets/:id`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | My Queue | Unassigned | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  ← Back to My Queue                                             │
│                                                                  │
│  TKT-0008 — Email client crashing             [P1] [In Progress] │
│  🔴 SLA BREACHED  |  Category: Software  |  Created: 9:00 AM    │
│                                                                  │
│  ── STATUS TRACKER ──────────────────────────────────────────   │
│  [● Open] ──── [● In Progress] ──── [○ Resolved] ──── [○ Closed]│
│    ✓ 9:00 AM    ✓ 9:15 AM                                        │
│                                                                  │
│  ── DESCRIPTION ─────────────────────────────────────────────   │
│  Outlook crashes on startup after the latest patch.              │
│                                                                  │
│  ── RAISED BY ───────────────────────────────────────────────   │
│  Priya Nair (EMP-021)                                            │
│                                                                  │
│  ── COMMENTS ────────────────────────────────────────────────   │
│  Priya Nair – 9:05 AM:                                           │
│  "Also tried safe mode, still crashing."                         │
│                                                                  │
│  ── ACTIONS ─────────────────────────────────────────────────   │
│                                                                  │
│  Status = Open:                                                  │
│    [Start Working]  → status: In Progress                       │
│                                                                  │
│  Status = In Progress:                                           │
│    [Mark as Resolved]  → expands resolution note input:         │
│      Resolution Note * [______________________________________]  │
│      [Confirm Resolve]                                           │
│                                                                  │
│    [Reassign Ticket]  → expands reassign form:                  │
│      Reassign to: [Agent dropdown ▼]                            │
│      Reason *:    [______________________________________]       │
│      [Confirm Reassign]                                          │
└─────────────────────────────────────────────────────────────────┘

Navigation / Actions from this page:
  ← Back ──────────────────────────────────────────────── → /agent/queue

  [Start Working] → PATCH /tickets/:id/status { "status": "In Progress" }
      ✅ Status badge updates to In Progress; action changes to "Mark as Resolved"

  [Mark as Resolved] → shows resolution note field
      [Confirm Resolve] → PATCH /tickets/:id/status
                          { "status": "Resolved", "resolutionNote": "..." }
          ✅ Status updates; ticket moves to Resolved section in queue
          ❌ Empty note → inline error "Resolution note is required"

  [Reassign Ticket] → shows reassign form
      [Confirm Reassign] → PATCH /tickets/:id/reassign
                           { "assignTo": "EMP-055", "comment": "..." }
          ✅ Ticket leaves agent's queue; toast "Ticket reassigned to [Name]"
              ──────────────────────────────────────────── → /agent/queue
          ❌ Missing comment → inline error "Reassignment comment is required"
```

---

### IT Agent Flow Diagram

```
/login ──(IT Agent)──▶ /agent/queue (My Queue — landing)
                             │                       ▲
             ┌───────────────┼───────────────┐       │ (self-assign)
             ▼               ▼               ▼       │
        /tickets/:id    /agent/unassigned  /profile   │
        (Work View)           │                       │
             │           [Assign to Me] ──────────────┘
    ┌────────┴─────────────────────────────┐
    │  [Start Working]   → status update  │
    │  [Mark Resolved]   → + note input   │
    │  [Reassign]        → + agent + note │
    └──────────────────────────────────────┘
             │
             ▼
        /agent/queue (on action success)
```

---

## 5. IT Admin Flow

### Landing Page: Admin Dashboard (`/admin/dashboard`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | Dashboard | All Tickets | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  PAGE: Admin Dashboard                                           │
│                                                                  │
│  ── KPI STAT CARDS (clickable) ─────────────────────────────   │
│  ┌───────────┐ ┌───────────┐ ┌───────────────┐ ┌────────────┐  │
│  │ 12        │ │ 8         │ │ 5             │ │ 3          │  │
│  │ Open      │ │ In        │ │ Resolved      │ │ SLA        │  │
│  │ Tickets   │ │ Progress  │ │ Today         │ │ Breached   │  │
│  └───────────┘ └───────────┘ └───────────────┘ └────────────┘  │
│    (click each card → /admin/tickets?status=Open etc.)          │
│                                                                  │
│  ── ⚠ UNASSIGNED > 30 MIN ──────────────────────────────────   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ TKT-0045 | VPN not connecting | P1 | 47 min unassigned   │   │
│  │ [Assign Now]                                              │   │
│  └──────────────────────────────────────────────────────────┘   │
│  (Empty: "All tickets are assigned. ✓")                          │
│                                                                  │
│  ── SLA BREACH BREAKDOWN ────────────────────────────────────   │
│  By Category:                                                    │
│  Hardware: 1  |  Software: 0  |  Network: 2  |  Access: 0       │
│                                                                  │
│  By Priority:                                                    │
│  P1: 2  |  P2: 1  |  P3: 0                                      │
│  (click count → /admin/tickets?slaBreach=true&category=Network)  │
│                                                                  │
│  ── WEEKLY SUMMARY REPORT ───────────────────────────────────   │
│  Week: 22 Jun – 28 Jun 2026   [← Prev Week]  [Next Week →]      │
│  Total Created: 34  |  Resolved: 28                              │
│  Avg Resolution: 3h 5m                                           │
│  Breach by Category:                                             │
│  Hardware: 2 | Software: 1 | Network: 3 | Access: 0             │
└─────────────────────────────────────────────────────────────────┘

Navigation from this page:
  KPI card click ──────────────────────────── → /admin/tickets (pre-filtered)
  SLA breach count click ──────────────────── → /admin/tickets (pre-filtered)
  [Assign Now] on flagged ticket ─────────────── inline assignment dropdown
  All Tickets (nav) ──────────────────────────── → /admin/tickets
  Profile (nav) ───────────────────────────────── → /profile
  [← Prev Week] / [Next Week →] ─────────── reload weekly report section
```

---

### All Tickets (`/admin/tickets`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | Dashboard | All Tickets | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  PAGE: All Tickets                                               │
│                                                                  │
│  FILTERS:                                                        │
│  Status [All ▼]  Category [All ▼]  Priority [All ▼]            │
│  [x] SLA Breached only    [x] Unassigned only                   │
│                                                                  │
│  TICKET TABLE:                                                   │
│  ┌───────┬──────────────────────────┬────────┬────┬────────────┐│
│  │Ticket │ Title                    │Category│Pri │ Status     ││
│  ├───────┼──────────────────────────┼────────┼────┼────────────┤│
│  │TKT-045│ VPN not connecting       │Network │ P1 │⚠ Open/Unflag│
│  │TKT-008│ Email client crashing    │Software│ P1 │🔴 In Progress│
│  │TKT-001│ Laptop screen flickering │Hardware│ P2 │ Open        │
│  └───────┴──────────────────────────┴────────┴────┴────────────┘│
│                                                                  │
│  Pagination: [← Prev]  Page 1 of 3  [Next →]                   │
└─────────────────────────────────────────────────────────────────┘

Navigation from this page:
  Click any ticket row ───────────────────────────── → /tickets/:id (admin view)
  Dashboard (nav) ───────────────────────────────── → /admin/dashboard
```

---

### Ticket Detail — Admin View (`/tickets/:id`)

```
┌─────────────────────────────────────────────────────────────────┐
│  TOP NAV: DeskFlow logo | Dashboard | All Tickets | Profile | Logout│
├─────────────────────────────────────────────────────────────────┤
│  ← Back to All Tickets                                          │
│                                                                  │
│  TKT-0045 — VPN not connecting             [P1] [Open] [⚠ 47min]│
│  Category: Network  |  Raised by: Meena (EMP-010)               │
│  Created: 28 Jun 2026 1:43 PM                                    │
│                                                                  │
│  ── STATUS TRACKER ──────────────────────────────────────────   │
│  [● Open] ──── [○ In Progress] ──── [○ Resolved] ──── [○ Closed]│
│    ✓ 1:43 PM                                                     │
│                                                                  │
│  ── DESCRIPTION ─────────────────────────────────────────────   │
│  Cannot connect to corporate VPN from home network.              │
│                                                                  │
│  ── ASSIGN TICKET ───────────────────────────────────────────   │
│  Assigned to: [Unassigned]                                       │
│  Assign to: [ Select Agent ▼ ]  [Assign]                        │
│                                                                  │
│  ── RESOLUTION ──────────────────────────────────────────────   │
│  (shown when Resolved/Closed)                                    │
│                                                                  │
│  ── COMMENTS ────────────────────────────────────────────────   │
│  (list of all employee comments)                                 │
│                                                                  │
│  ── AUDIT TRAIL ─────────────────────────────────────────────   │
│  28 Jun 1:43 PM  – EMP-010 created ticket                        │
│  (all status changes, assignments listed here)                   │
│                                                                  │
│  ── DANGER ZONE ─────────────────────────────────────────────   │
│  [🗑 Delete Ticket]                                              │
└─────────────────────────────────────────────────────────────────┘

Navigation / Actions from this page:
  ← Back ─────────────────────────────────────────── → /admin/tickets

  [Assign] → PATCH /tickets/:id/assign { "assignTo": "EMP-042" }
      ✅ "Assigned to [Agent Name]" toast; Assign section updates

  [🗑 Delete Ticket] → confirmation modal:
      "Permanently delete TKT-0045? This cannot be undone."
      [Confirm Delete] → DELETE /tickets/:id
          ✅ ──────────────────────────────────────── → /admin/tickets
```

---

### IT Admin Flow Diagram

```
/login ──(IT Admin)──▶ /admin/dashboard (landing)
                              │
             ┌────────────────┼──────────────────────┐
             ▼                ▼                       ▼
      /admin/tickets       /profile         inline assign
      (All Tickets)        (Profile)        (on dashboard)
             │
             ▼
       /tickets/:id (Admin View)
             │
    ┌────────┴──────────────────────┐
    │  [Assign Ticket] → dropdown   │
    │  [Delete Ticket] → modal      │
    └───────────────────────────────┘
             │
             ▼
      /admin/tickets (on action success)
```

---

## 6. Shared Components

### Top Navigation Bar

Rendered on all authenticated pages. Content changes by role:

| Element | Employee | IT Agent | IT Admin |
|---------|----------|----------|----------|
| Logo (DeskFlow) | ✅ → /tickets | ✅ → /agent/queue | ✅ → /admin/dashboard |
| My Tickets | ✅ | — | — |
| My Queue | — | ✅ | — |
| Unassigned | — | ✅ | — |
| Dashboard | — | — | ✅ |
| All Tickets | — | — | ✅ |
| Profile | ✅ | ✅ | ✅ |
| Logout | ✅ | ✅ | ✅ |

---

### My Profile (`/profile`)

Accessible by all roles from the top nav.

```
┌─────────────────────────────────────────────────────────────────┐
│  PAGE: My Profile                                                │
│                                                                  │
│  Employee ID:  EMP-001          (read-only, greyed out)         │
│  Role:         Employee         (read-only, greyed out)         │
│  Name *        [Ravi Kumar    ]  (editable)                     │
│  Email *       [ravi@corp.com ]  (editable)                     │
│  Mobile *      [9876543210    ]  (editable)                     │
│                                                                  │
│  [Cancel]   [Save Changes]                                      │
└─────────────────────────────────────────────────────────────────┘

Navigation / Actions:
  [Save Changes] → PATCH /users/me
      ✅ "Profile updated successfully" toast; stays on same page
      ❌ Duplicate email → inline error on email field
      ❌ Invalid mobile → inline error on mobile field
  [Cancel] → discard changes; stays on same page
```

---

### Session Expiry

Applies to all authenticated pages.

```
  Any page (15 min inactivity)
      │
      ▼
  Session Expired Modal / Toast:
  "Your session has expired. Please log in again."
      │
      ▼
  /login  (token cleared from storage)
```

---

### Status & SLA Badges (used across all list views)

| Ticket State | Badge Color | Label |
|-------------|-------------|-------|
| Open | Blue | Open |
| In Progress | Yellow | In Progress |
| Resolved | Green | Resolved |
| Closed | Grey | Closed |
| SLA Breached | Red | 🔴 SLA Breached |
| Unassigned >30 min | Orange | ⚠ Unassigned Xmin |

---

## 7. Complete Page Inventory

| Route | Page Name | Roles | Auth Required |
|-------|-----------|-------|---------------|
| `/register` | Register | All | ❌ No |
| `/login` | Login — Email + OTP (single page) | All | ❌ No |
| `/tickets` | My Tickets | Employee | ✅ Yes |
| `/tickets/new` | Create Ticket | Employee | ✅ Yes |
| `/tickets/:id` | Ticket Detail (Employee view) | Employee | ✅ Yes |
| `/agent/queue` | My Assigned Queue | IT Agent | ✅ Yes |
| `/agent/unassigned` | Unassigned Tickets Pool | IT Agent | ✅ Yes |
| `/tickets/:id` | Ticket Work View (Agent view) | IT Agent | ✅ Yes |
| `/admin/dashboard` | Admin Dashboard + Weekly Report | IT Admin | ✅ Yes |
| `/admin/tickets` | All Tickets | IT Admin | ✅ Yes |
| `/tickets/:id` | Ticket Detail (Admin view) | IT Admin | ✅ Yes |
| `/profile` | My Profile | All roles | ✅ Yes |

**Total unique routes: 9**  
**`/tickets/:id` renders 3 different views** depending on the authenticated user's role — same URL, context-aware content and actions.

---

*End of UI Flow Documentation*
