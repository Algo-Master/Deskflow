# DeskFlow — REST API Specification

**Project**: DeskFlow — IT Helpdesk Ticket System  
**API Version**: v1  
**Base URL**: `http://localhost:3000/api/v1`  
**Date**: June 28, 2026  
**Auth**: Bearer Token (JWT, 15-min sliding expiry)

---

## Table of Contents

1. [Overview](#1-overview)
2. [Authentication](#2-authentication)
3. [Common Response Format](#3-common-response-format)
4. [Error Handling](#4-error-handling)
5. [API Endpoints](#5-api-endpoints)
   - [Auth](#51-auth)
   - [Users](#52-users)
   - [Tickets](#53-tickets)
   - [Comments](#54-comments)
   - [Dashboard](#55-dashboard)
6. [Data Models](#6-data-models)

---

## 1. Overview

DeskFlow is an internal IT helpdesk REST API for TechCorp. It allows employees to raise and track IT support tickets, IT agents to manage their work queue, and IT admins to oversee operations via dashboards and SLA tracking.

**Roles**: `Employee`, `IT Agent`, `IT Admin`  
**Ticket Statuses**: `Open` → `In Progress` → `Resolved` → `Closed`  
**SLA Targets**: P1 = 2h, P2 = 4h, P3 = 8h (wall-clock time from creation)

---

## 2. Authentication

All endpoints except `POST /auth/register` and `POST /auth/login` require a Bearer token.

```
Authorization: Bearer <jwt-token>
```

- Token expires after **15 minutes of inactivity** (sliding window).
- Every successful API request resets the expiry timer.
- Expired tokens return `401 Unauthorized`.

---

## 3. Common Response Format

**Success:**
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful"
}
```

**Success (List):**
```json
{
  "success": true,
  "data": [ ... ],
  "count": 25,
  "message": "Tickets retrieved"
}
```

---

## 4. Error Handling

**Error Response:**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable description",
    "details": [
      { "field": "email", "message": "Must be a valid email" }
    ]
  }
}
```

**Error Codes:**

| HTTP Status | Code | When |
|-------------|------|------|
| 400 | `VALIDATION_ERROR` | Invalid input data |
| 401 | `UNAUTHORIZED` | Missing/expired token |
| 403 | `FORBIDDEN` | Insufficient role permissions |
| 404 | `NOT_FOUND` | Resource doesn't exist |
| 409 | `CONFLICT` | Duplicate resource (email, employee ID) or race condition |
| 422 | `BUSINESS_RULE_VIOLATION` | Action violates a business rule (e.g., skipping status) |

---

## 5. API Endpoints

### 5.1 Auth

---

#### Register User

`POST /api/v1/auth/register`

**Auth**: None

**Request Body:**
```json
{
  "employeeId": "EMP-001",
  "name": "Ravi Kumar",
  "email": "ravi.kumar@techcorp.com",
  "mobile": "9876543210",
  "role": "Employee"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `employeeId` | string | Yes | Unique across all users |
| `name` | string | Yes | 1–100 characters |
| `email` | string | Yes | Valid email, unique |
| `mobile` | string | Yes | Valid mobile number format |
| `role` | string | Yes | Enum: `Employee`, `IT Agent`, `IT Admin` |

**201 Created:**
```json
{
  "success": true,
  "data": {
    "employeeId": "EMP-001",
    "name": "Ravi Kumar",
    "email": "ravi.kumar@techcorp.com",
    "role": "Employee"
  },
  "message": "Registration successful"
}
```

**409 Conflict:**
```json
{
  "success": false,
  "error": {
    "code": "CONFLICT",
    "message": "Employee ID already registered"
  }
}
```

**cURL:**
```bash
curl -X POST http://localhost:3000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "employeeId": "EMP-001",
    "name": "Ravi Kumar",
    "email": "ravi.kumar@techcorp.com",
    "mobile": "9876543210",
    "role": "Employee"
  }'
```

---

#### Request OTP

`POST /api/v1/auth/login`

**Auth**: None

**Request Body:**
```json
{
  "email": "ravi.kumar@techcorp.com"
}
```

**200 OK:**
```json
{
  "success": true,
  "data": {
    "message": "OTP sent to ravi.kumar@techcorp.com"
  },
  "message": "OTP generated"
}
```

**404 Not Found:**
```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Email not found. Please register first"
  }
}
```

---

#### Verify OTP

`POST /api/v1/auth/verify-otp`

**Auth**: None

Any 4-digit number (1000–9999) is accepted as valid OTP (mock).

**Request Body:**
```json
{
  "email": "ravi.kumar@techcorp.com",
  "otp": "1234"
}
```

**200 OK:**
```json
{
  "success": true,
  "data": {
    "token": "<jwt-token>",
    "user": {
      "employeeId": "EMP-001",
      "name": "Ravi Kumar",
      "email": "ravi.kumar@techcorp.com",
      "role": "Employee"
    }
  },
  "message": "Login successful"
}
```

**401 Unauthorized:**
```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid OTP"
  }
}
```

**cURL:**
```bash
curl -X POST http://localhost:3000/api/v1/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"email": "ravi.kumar@techcorp.com", "otp": "1234"}'
```

---

### 5.2 Users

---

#### Get My Profile

`GET /api/v1/users/me`

**Auth**: Required (any role)

**200 OK:**
```json
{
  "success": true,
  "data": {
    "employeeId": "EMP-001",
    "name": "Ravi Kumar",
    "email": "ravi.kumar@techcorp.com",
    "mobile": "9876543210",
    "role": "Employee"
  }
}
```

---

#### Update My Profile

`PATCH /api/v1/users/me`

**Auth**: Required (any role)

Only `name`, `mobile`, and `email` can be updated. `employeeId` and `role` are immutable.

**Request Body** (all fields optional, at least one required):
```json
{
  "name": "Ravi S. Kumar",
  "mobile": "9876500000",
  "email": "ravi.s.kumar@techcorp.com"
}
```

**200 OK:**
```json
{
  "success": true,
  "data": {
    "employeeId": "EMP-001",
    "name": "Ravi S. Kumar",
    "email": "ravi.s.kumar@techcorp.com",
    "mobile": "9876500000",
    "role": "Employee"
  },
  "message": "Profile updated successfully"
}
```

**409 Conflict** (duplicate email):
```json
{
  "success": false,
  "error": {
    "code": "CONFLICT",
    "message": "This email is already in use"
  }
}
```

**cURL:**
```bash
curl -X PATCH http://localhost:3000/api/v1/users/me \
  -H "Authorization: Bearer <jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ravi S. Kumar"}'
```

---

### 5.3 Tickets

---

#### Create Ticket

`POST /api/v1/tickets`

**Auth**: Required  
**Role**: `Employee` only

**Request Body:**
```json
{
  "title": "Laptop screen flickering",
  "description": "My laptop screen flickers when connected to the dock.",
  "category": "Hardware",
  "priority": "P2",
  "notes": "Started after the latest Windows update"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `title` | string | Yes | 1–200 characters |
| `description` | string | Yes | 1–2000 characters |
| `category` | string | Yes | Enum: `Hardware`, `Software`, `Network`, `Access` |
| `priority` | string | Yes | Enum: `P1`, `P2`, `P3` |
| `notes` | string | No | 0–500 characters, text only |

**201 Created:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "title": "Laptop screen flickering",
    "description": "My laptop screen flickers when connected to the dock.",
    "category": "Hardware",
    "priority": "P2",
    "status": "Open",
    "notes": "Started after the latest Windows update",
    "createdBy": "EMP-001",
    "assignedTo": null,
    "slaTarget": "2026-06-28T18:30:00Z",
    "slaBreach": false,
    "createdAt": "2026-06-28T14:30:00Z",
    "updatedAt": "2026-06-28T14:30:00Z"
  },
  "message": "Ticket created successfully"
}
```

**cURL:**
```bash
curl -X POST http://localhost:3000/api/v1/tickets \
  -H "Authorization: Bearer <jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Laptop screen flickering",
    "description": "My laptop screen flickers when connected to the dock.",
    "category": "Hardware",
    "priority": "P2"
  }'
```

---

#### List Tickets

`GET /api/v1/tickets`

**Auth**: Required  
**Role-Based Filtering** (automatic, enforced server-side):
- `Employee` → sees only their own tickets
- `IT Agent` → sees their assigned tickets + unassigned tickets
- `IT Admin` → sees all tickets

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `status` | string | — | Filter: `Open`, `In Progress`, `Resolved`, `Closed` |
| `category` | string | — | Filter: `Hardware`, `Software`, `Network`, `Access` |
| `priority` | string | — | Filter: `P1`, `P2`, `P3` |
| `slaBreach` | boolean | — | Filter: `true` for breached only |
| `unassigned` | boolean | — | Filter: `true` for unassigned only (Agent/Admin) |
| `page` | integer | 1 | Page number |
| `limit` | integer | 20 | Items per page (max: 100) |

**200 OK:**
```json
{
  "success": true,
  "data": [
    {
      "ticketNumber": "TKT-0001",
      "title": "Laptop screen flickering",
      "category": "Hardware",
      "priority": "P2",
      "status": "Open",
      "createdBy": "EMP-001",
      "assignedTo": null,
      "slaBreach": false,
      "createdAt": "2026-06-28T14:30:00Z"
    }
  ],
  "count": 1,
  "page": 1,
  "totalPages": 1,
  "message": "Tickets retrieved"
}
```

**cURL:**
```bash
curl http://localhost:3000/api/v1/tickets?status=Open&priority=P1 \
  -H "Authorization: Bearer <jwt-token>"
```

---

#### Get Ticket Details

`GET /api/v1/tickets/:ticketNumber`

**Auth**: Required  
**Access**: Ticket owner (Employee), assigned Agent, or any Admin

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "title": "Laptop screen flickering",
    "description": "My laptop screen flickers when connected to the dock.",
    "category": "Hardware",
    "priority": "P2",
    "status": "Open",
    "notes": "Started after the latest Windows update",
    "createdBy": {
      "employeeId": "EMP-001",
      "name": "Ravi Kumar"
    },
    "assignedTo": null,
    "resolutionNote": null,
    "resolvedAt": null,
    "slaBreach": false,
    "slaTarget": "2026-06-28T18:30:00Z",
    "createdAt": "2026-06-28T14:30:00Z",
    "updatedAt": "2026-06-28T14:30:00Z",
    "statusHistory": [
      {
        "fromStatus": null,
        "toStatus": "Open",
        "changedBy": "EMP-001",
        "changedAt": "2026-06-28T14:30:00Z"
      }
    ],
    "comments": []
  }
}
```

---

#### Assign Ticket

`PATCH /api/v1/tickets/:ticketNumber/assign`

**Auth**: Required  
**Role**: `IT Admin` (assign to any agent) or `IT Agent` (self-assign only)

**Request Body — Admin assigning to an agent:**
```json
{
  "assignTo": "EMP-042"
}
```

**Request Body — Agent self-assigning** (omit `assignTo` or set to self):
```json
{}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `assignTo` | string | No | Employee ID of an IT Agent. If omitted, assigns to the requesting agent. |

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "assignedTo": "EMP-042",
    "status": "Open"
  },
  "message": "Ticket assigned to EMP-042"
}
```

**409 Conflict** (already assigned during concurrent self-assign):
```json
{
  "success": false,
  "error": {
    "code": "CONFLICT",
    "message": "This ticket has just been assigned to another agent"
  }
}
```

**cURL (self-assign):**
```bash
curl -X PATCH http://localhost:3000/api/v1/tickets/TKT-0001/assign \
  -H "Authorization: Bearer <jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

#### Reassign Ticket

`PATCH /api/v1/tickets/:ticketNumber/reassign`

**Auth**: Required  
**Role**: `IT Agent` (currently assigned to the ticket)

**Request Body:**
```json
{
  "assignTo": "EMP-055",
  "comment": "Reassigning to network team — this is a switch configuration issue"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `assignTo` | string | Yes | Employee ID of another IT Agent |
| `comment` | string | Yes | Non-empty reason for reassignment |

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "assignedTo": "EMP-055"
  },
  "message": "Ticket reassigned to EMP-055"
}
```

**400 Bad Request** (missing comment):
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Reassignment comment is required"
  }
}
```

---

#### Update Ticket Status

`PATCH /api/v1/tickets/:ticketNumber/status`

**Auth**: Required  
**Role**: `IT Agent` (assigned to the ticket)

Status transitions must follow the workflow: `Open` → `In Progress` → `Resolved`.

**Request Body — Start working:**
```json
{
  "status": "In Progress"
}
```

**Request Body — Mark resolved (resolution note required):**
```json
{
  "status": "Resolved",
  "resolutionNote": "Replaced the docking station cable. Screen no longer flickers."
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `status` | string | Yes | Next valid status in the workflow |
| `resolutionNote` | string | Conditional | Required when `status` = `Resolved`, 1–2000 chars |

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "status": "Resolved",
    "resolutionNote": "Replaced the docking station cable. Screen no longer flickers.",
    "resolvedAt": "2026-06-28T16:15:00Z"
  },
  "message": "Ticket status updated to Resolved"
}
```

**422 Business Rule Violation** (skipping status):
```json
{
  "success": false,
  "error": {
    "code": "BUSINESS_RULE_VIOLATION",
    "message": "Cannot transition from Open to Resolved. Must go through In Progress first."
  }
}
```

**cURL:**
```bash
curl -X PATCH http://localhost:3000/api/v1/tickets/TKT-0001/status \
  -H "Authorization: Bearer <jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```

---

#### Reopen Ticket

`POST /api/v1/tickets/:ticketNumber/reopen`

**Auth**: Required  
**Role**: `Employee` (original ticket creator only)  
**Constraint**: Only within 24 hours of `resolvedAt` timestamp

**Request Body:**
```json
{
  "reason": "Issue has recurred after restarting the laptop"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `reason` | string | Yes | Non-empty reopen reason |

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001",
    "status": "Open"
  },
  "message": "Ticket reopened"
}
```

**422 Business Rule Violation** (past 24 hours):
```json
{
  "success": false,
  "error": {
    "code": "BUSINESS_RULE_VIOLATION",
    "message": "Reopen window has expired. Ticket was resolved more than 24 hours ago."
  }
}
```

---

#### Delete Ticket

`DELETE /api/v1/tickets/:ticketNumber`

**Auth**: Required  
**Role**: `IT Admin` (any ticket) or `Employee` (own tickets only)

**200 OK:**
```json
{
  "success": true,
  "data": {
    "ticketNumber": "TKT-0001"
  },
  "message": "Ticket deleted permanently"
}
```

**403 Forbidden** (IT Agent attempting delete):
```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "IT Agents cannot delete tickets"
  }
}
```

**cURL:**
```bash
curl -X DELETE http://localhost:3000/api/v1/tickets/TKT-0001 \
  -H "Authorization: Bearer <jwt-token>"
```

---

### 5.4 Comments

---

#### Add Comment to Ticket

`POST /api/v1/tickets/:ticketNumber/comments`

**Auth**: Required  
**Role**: `Employee` (own ticket, status = `Open` only)

**Request Body:**
```json
{
  "text": "I also noticed this happens when using an external monitor."
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `text` | string | Yes | 1–1000 characters |

**201 Created:**
```json
{
  "success": true,
  "data": {
    "commentId": "cmt-001",
    "ticketNumber": "TKT-0001",
    "text": "I also noticed this happens when using an external monitor.",
    "author": {
      "employeeId": "EMP-001",
      "name": "Ravi Kumar"
    },
    "createdAt": "2026-06-28T15:00:00Z"
  },
  "message": "Comment added"
}
```

**403 Forbidden** (ticket not in Open status):
```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "Comments can only be added to tickets with status Open"
  }
}
```

---

#### List Comments on a Ticket

`GET /api/v1/tickets/:ticketNumber/comments`

**Auth**: Required  
**Access**: Ticket owner, assigned Agent, or Admin

**200 OK:**
```json
{
  "success": true,
  "data": [
    {
      "commentId": "cmt-001",
      "text": "I also noticed this happens when using an external monitor.",
      "author": {
        "employeeId": "EMP-001",
        "name": "Ravi Kumar"
      },
      "createdAt": "2026-06-28T15:00:00Z"
    }
  ],
  "count": 1
}
```

---

### 5.5 Dashboard

---

#### Admin Dashboard Summary

`GET /api/v1/dashboard/admin`

**Auth**: Required  
**Role**: `IT Admin` only

**200 OK:**
```json
{
  "success": true,
  "data": {
    "openCount": 12,
    "inProgressCount": 8,
    "resolvedTodayCount": 5,
    "slaBreachedCount": 3,
    "unassignedOver30Min": [
      {
        "ticketNumber": "TKT-0045",
        "title": "VPN not connecting",
        "priority": "P1",
        "minutesUnassigned": 47,
        "createdAt": "2026-06-28T13:43:00Z"
      }
    ],
    "slaBreachByCategory": {
      "Hardware": 1,
      "Software": 0,
      "Network": 2,
      "Access": 0
    },
    "slaBreachByPriority": {
      "P1": 2,
      "P2": 1,
      "P3": 0
    }
  }
}
```

---

#### Admin Weekly Report

`GET /api/v1/dashboard/admin/weekly-report`

**Auth**: Required  
**Role**: `IT Admin` only

**Query Parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `weekOf` | string (date) | Current week | ISO date within the target week (e.g., `2026-06-23`) |

**200 OK:**
```json
{
  "success": true,
  "data": {
    "weekStart": "2026-06-22",
    "weekEnd": "2026-06-28",
    "totalTicketsCreated": 34,
    "totalTicketsResolved": 28,
    "avgResolutionTimeMinutes": 185,
    "breachCountByCategory": {
      "Hardware": 2,
      "Software": 1,
      "Network": 3,
      "Access": 0
    }
  }
}
```

---

#### Agent Dashboard

`GET /api/v1/dashboard/agent`

**Auth**: Required  
**Role**: `IT Agent` only

Returns the agent's tickets grouped by status.

**200 OK:**
```json
{
  "success": true,
  "data": {
    "open": [
      {
        "ticketNumber": "TKT-0012",
        "title": "Cannot access shared drive",
        "priority": "P2",
        "createdAt": "2026-06-28T10:00:00Z"
      }
    ],
    "inProgress": [
      {
        "ticketNumber": "TKT-0008",
        "title": "Email client crashing",
        "priority": "P1",
        "createdAt": "2026-06-28T09:00:00Z"
      }
    ],
    "resolved": []
  }
}
```

---

#### Employee Ticket Tracker

`GET /api/v1/dashboard/employee`

**Auth**: Required  
**Role**: `Employee` only

Returns the employee's tickets with status stage indicators.

**200 OK:**
```json
{
  "success": true,
  "data": [
    {
      "ticketNumber": "TKT-0001",
      "title": "Laptop screen flickering",
      "status": "In Progress",
      "priority": "P2",
      "stages": {
        "open": { "reached": true, "at": "2026-06-28T14:30:00Z" },
        "inProgress": { "reached": true, "at": "2026-06-28T14:45:00Z" },
        "resolved": { "reached": false, "at": null },
        "closed": { "reached": false, "at": null }
      }
    }
  ],
  "count": 1
}
```

---

## 6. Data Models

### User

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `employeeId` | string | PK, unique, immutable | e.g., `EMP-001` |
| `name` | string | 1–100 chars | Mutable |
| `email` | string | Unique, valid email | Mutable |
| `mobile` | string | Valid format | Mutable |
| `role` | enum | `Employee`, `IT Agent`, `IT Admin` | Immutable |
| `createdAt` | datetime | Auto-set | — |

### Ticket

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `ticketNumber` | string | PK, unique, sequential | `TKT-XXXX`, never reused |
| `title` | string | 1–200 chars | — |
| `description` | string | 1–2000 chars | — |
| `category` | enum | `Hardware`, `Software`, `Network`, `Access` | — |
| `priority` | enum | `P1`, `P2`, `P3` | Immutable after creation |
| `status` | enum | `Open`, `In Progress`, `Resolved`, `Closed` | Workflow-enforced |
| `notes` | string | 0–500 chars, optional | Text only |
| `createdBy` | string | FK → User.employeeId | Immutable |
| `assignedTo` | string | FK → User.employeeId, nullable | Must be IT Agent role |
| `resolutionNote` | string | 1–2000 chars | Required when resolving |
| `slaBreach` | boolean | Default: false | Permanent once true |
| `slaTarget` | datetime | Auto-calculated | Based on priority + createdAt |
| `resolvedAt` | datetime | Nullable | Set when status → Resolved |
| `closedAt` | datetime | Nullable | Auto-set 24h after resolvedAt |
| `createdAt` | datetime | Auto-set | SLA clock starts here |
| `updatedAt` | datetime | Auto-updated | — |

### Comment

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `commentId` | string | PK | Auto-generated |
| `ticketNumber` | string | FK → Ticket | — |
| `text` | string | 1–1000 chars | — |
| `authorId` | string | FK → User.employeeId | — |
| `createdAt` | datetime | Auto-set | — |

### AuditLog

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `logId` | string | PK | Auto-generated |
| `ticketNumber` | string | FK → Ticket | — |
| `action` | string | e.g., `STATUS_CHANGE`, `ASSIGNED`, `REASSIGNED`, `DELETED` | — |
| `fromValue` | string | Nullable | Previous status/assignee |
| `toValue` | string | Nullable | New status/assignee |
| `performedBy` | string | FK → User.employeeId | — |
| `reason` | string | Nullable | Reassignment comment, reopen reason |
| `createdAt` | datetime | Auto-set, immutable | — |

---

## Endpoint Summary Table

| Method | Path | Role(s) | Description |
|--------|------|---------|-------------|
| POST | `/auth/register` | Public | Register new user |
| POST | `/auth/login` | Public | Request OTP |
| POST | `/auth/verify-otp` | Public | Verify OTP, get JWT |
| GET | `/users/me` | Any | Get own profile |
| PATCH | `/users/me` | Any | Update own profile |
| POST | `/tickets` | Employee | Create ticket |
| GET | `/tickets` | Any | List tickets (role-filtered) |
| GET | `/tickets/:ticketNumber` | Any | Get ticket details |
| PATCH | `/tickets/:ticketNumber/assign` | Admin, Agent | Assign / self-assign ticket |
| PATCH | `/tickets/:ticketNumber/reassign` | Agent | Reassign to another agent |
| PATCH | `/tickets/:ticketNumber/status` | Agent | Update ticket status |
| POST | `/tickets/:ticketNumber/reopen` | Employee | Reopen resolved ticket |
| DELETE | `/tickets/:ticketNumber` | Admin, Employee | Delete ticket |
| POST | `/tickets/:ticketNumber/comments` | Employee | Add comment (Open status only) |
| GET | `/tickets/:ticketNumber/comments` | Any | List ticket comments |
| GET | `/dashboard/admin` | Admin | Admin dashboard summary |
| GET | `/dashboard/admin/weekly-report` | Admin | Weekly summary report |
| GET | `/dashboard/agent` | Agent | Agent's ticket queue by status |
| GET | `/dashboard/employee` | Employee | Employee ticket status tracker |

---

*Total Endpoints: 19*  
*All paths are prefixed with `/api/v1`*  
*All protected endpoints require `Authorization: Bearer <jwt-token>`*
