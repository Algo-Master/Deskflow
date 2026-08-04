# DeskFlow — IT Helpdesk Ticket System
## User Stories Document

**Project**: DeskFlow — IT Helpdesk Ticket System
**Version**: 2.0
**Date**: June 30, 2026
**Format**: INVEST-compliant card format per generate-user-story skill
**Stakeholders**: Arun Pillai (IT Head), Meena Joshi (Business Analyst)

---

## Table of Contents
1. [Module 1 — User Management](#module-1--user-management)
2. [Module 2 — Ticket Creation](#module-2--ticket-creation)
3. [Module 3 — Ticket Assignment](#module-3--ticket-assignment)
4. [Module 4 — Ticket Resolution](#module-4--ticket-resolution)
5. [Module 5 — SLA Tracking](#module-5--sla-tracking)
6. [Module 6 — Reports & Dashboard](#module-6--reports--dashboard)
7. [Non-Functional Requirements](#non-functional-requirements)

---

## Module 1 — User Management

---

### US-001: Employee Self-Registration

```
Story Title:  Employee Self-Registration via Portal
Epic:         User Management
Persona:      New Employee (first-time user with no existing account)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As a **new employee**,
> I want to **self-register in the helpdesk system using my employee ID, name, email, mobile number, and role**,
> So that **I can access the portal and raise IT tickets without requiring manual account creation by an admin**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am a new user and I open the registration page | I view the form | I see input fields for Employee ID, Name, Email, Mobile Number, and Role |
| AC-02 | I have filled in all required fields with valid data | I click Submit | My account is created and I am redirected to the login page with a success message |
| AC-03 | I am selecting a role during registration | I open the role dropdown | I see exactly three options: Employee, IT Admin, IT Agent |
| AC-04 | I enter an email address in an invalid format (e.g., missing @) | I click Submit | I see the inline error: *"Invalid email format"* |
| AC-05 | I leave any required field empty | I click Submit | I see an inline error for each empty field indicating it is required |
| AC-06 | I enter an Employee ID that already exists in the system | I click Submit | I see the error: *"Employee ID already registered"* |
| AC-07 | I enter an email address that is already registered | I click Submit | I see the error: *"This email is already in use"* |
| AC-08 | I enter a mobile number with an invalid format | I click Submit | I see the error: *"Invalid mobile number format"* |

**Notes**
- All seven fields are mandatory; no optional fields on this form.
- Employee ID and Role become immutable after account creation.
- Email must be globally unique across all users in the system.

**Dependencies**
- US-002 (Login) — registration leads directly into the login flow.

---

### US-002: Login with Email and Mock OTP

```
Story Title:  Secure Login with Email and 4-Digit OTP
Epic:         User Management
Persona:      Registered User (Employee, IT Agent, or IT Admin)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As a **registered user**,
> I want to **log in using my email and any 4-digit OTP**,
> So that **I can securely access the system and reach my role-appropriate dashboard without managing a password**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am on the login page | I enter my registered email and any 4-digit number as OTP, then click Login | I am authenticated and redirected to my role-specific dashboard |
| AC-02 | I am a registered Employee | I log in successfully | I am taken to the Employee dashboard showing my tickets |
| AC-03 | I am a registered IT Agent | I log in successfully | I am taken to the IT Agent queue showing my assigned tickets |
| AC-04 | I am a registered IT Admin | I log in successfully | I am taken to the IT Admin overview dashboard |
| AC-05 | I enter an email that is not registered | I click Login | I see the error: *"Email not found. Please register first"* |
| AC-06 | I enter an email in an invalid format | I click Login | I see the error: *"Please enter a valid email address"* |
| AC-07 | I enter a valid email but a non-4-digit string as OTP | I click Login | I see the error: *"OTP must be a 4-digit number"* |

**Notes**
- OTP is mocked: any valid 4-digit number (1000–9999) is accepted for any registered email.
- A user session is created upon successful authentication.
- Redirection target is determined by the user's registered role.

**Dependencies**
- US-001 (Registration) — user must have a registered account.
- US-024 (RBAC) — role-based redirection relies on access control setup.

---

### US-003: Update User Profile

```
Story Title:  Employee Updates Personal Contact Details
Epic:         User Management
Persona:      Logged-in Employee (any role)
Priority:     Should Have
Story Points: 2
```

**User Story**
> As a **logged-in user**,
> I want to **update my name, mobile number, and email on my profile page**,
> So that **my contact details stay current for ticket-related communication**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I navigate to my profile page | The page loads | I see my current Name, Mobile Number, and Email displayed in editable fields |
| AC-02 | I modify any allowed field with valid data | I click Save | My information is updated and I see: *"Profile updated successfully"* |
| AC-03 | I view my profile page | I look at the Employee ID and Role fields | They are displayed as read-only and cannot be edited |
| AC-04 | I change my email to one already used by another account | I click Save | I see the error: *"This email is already in use"* |
| AC-05 | I enter a mobile number in an invalid format | I click Save | I see the error: *"Invalid mobile number format"* |
| AC-06 | I start editing but then click Cancel | The cancel action completes | My original data is restored and no changes are saved |

**Notes**
- Only Name, Mobile, and Email are updatable.
- Employee ID and Role are immutable after initial registration.
- Email uniqueness constraint applies across all users.

**Dependencies**
- US-001 (Registration) — profile data originates from registration.
- US-002 (Login) — user must be authenticated to access the profile page.

---

## Module 2 — Ticket Creation

---

### US-004: Raise a New IT Ticket

```
Story Title:  Employee Submits a New IT Support Ticket
Epic:         Ticket Lifecycle
Persona:      Employee (logged-in, reporting an IT issue)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **employee**,
> I want to **raise a new IT ticket by specifying a title, description, category, and priority**,
> So that **the IT team receives a structured request and can resolve my issue in a traceable, prioritised manner**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as an Employee and open the Create Ticket page | The page loads | I see input fields for Title, Description, Category dropdown, and Priority dropdown |
| AC-02 | I open the Category dropdown | I view the options | I see exactly four choices: Hardware, Software, Network, Access |
| AC-03 | I open the Priority dropdown | I view the options | I see exactly three choices: P1, P2, P3 |
| AC-04 | I fill in all required fields and click Submit | Submission succeeds | The system generates a unique ticket number in the format TKT-XXXX and shows it in a confirmation message |
| AC-05 | A new ticket is created successfully | I check the ticket details | The status is set to **Open**, the ticket is **Unassigned**, and the SLA clock has started |
| AC-06 | I leave the Title or Description field empty | I click Submit | I see the error: *"Title and Description are required"* |
| AC-07 | I leave Category or Priority unselected | I click Submit | I see an inline error indicating each unselected dropdown is required |
| AC-08 | Two tickets are submitted simultaneously | Both are created | Each receives a unique, non-duplicate TKT-XXXX number |

**Notes**
- Ticket number format: `TKT-XXXX` where XXXX is a zero-padded sequential integer (e.g., TKT-0001).
- Priority is set by the employee at creation time; no auto-classification.
- SLA timer starts at the exact creation timestamp, calculated in absolute time (not business hours).

**Dependencies**
- US-026 (Unique Sequential Ticket Numbers) — ticket number generation must be thread-safe.
- US-017 (SLA Timer) — SLA clock starts upon ticket creation.
- US-024 (RBAC) — only Employees can create tickets.

---

### US-005: Attach a Text Note to a Ticket

```
Story Title:  Employee Adds Additional Context Note to Ticket
Epic:         Ticket Lifecycle
Persona:      Employee (creating or viewing their own ticket)
Priority:     Should Have
Story Points: 2
```

**User Story**
> As an **employee**,
> I want to **attach a short text note as additional context when creating a ticket**,
> So that **IT agents have extra information upfront and can resolve the issue faster**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am on the Create Ticket form | The page loads | I see an optional "Additional Notes" text field below the required fields |
| AC-02 | I enter text in the Additional Notes field and submit the ticket | Ticket is created | The note is saved and visible to IT staff in the ticket detail view |
| AC-03 | I leave the Additional Notes field empty and submit | Ticket is created | The ticket is created successfully without an error — the field is optional |
| AC-04 | I type more characters than the allowed limit | I exceed the limit | I see a character-count warning and am prevented from exceeding the maximum |
| AC-05 | An IT Agent views a ticket that has additional notes | They open the ticket detail | The notes are displayed clearly in the ticket information panel |

**Notes**
- Text-only input; file upload is explicitly out of scope.
- A reasonable character limit (e.g., 500 characters) should be enforced via both front-end and back-end validation.
- Notes are immutable after ticket submission.

**Dependencies**
- US-004 (Raise a New Ticket) — notes are part of the ticket creation flow.

---

### US-006: View My Raised Tickets

```
Story Title:  Employee Views a List of Their Own Tickets
Epic:         Ticket Lifecycle
Persona:      Employee (monitoring the status of issues they reported)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As an **employee**,
> I want to **view all tickets I have raised along with their current status**,
> So that **I can track the progress of my IT issues and know when action is being taken**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as an Employee and open "My Tickets" | The page loads | I see a list of all tickets I have raised, sorted by creation date (most recent first) |
| AC-02 | I view the ticket list | Each row is rendered | I can see: Ticket Number, Title, Category, Priority, Status, and Created Date |
| AC-03 | I click on a ticket in the list | The detail page opens | I see the full description, additional notes, all comments, and the audit history |
| AC-04 | I have raised no tickets | I open "My Tickets" | I see the message: *"You have not raised any tickets yet"* |
| AC-05 | I want to filter by status | I use the status filter | I can filter by: Open, In Progress, Resolved, Closed |
| AC-06 | The ticket list loads | I observe the load time | The page renders within 1 second (NFR-01) |

**Notes**
- Employees are strictly scoped to their own tickets; other users' tickets are never visible (NFR-02).
- Status values: Open, In Progress, Resolved, Closed.

**Dependencies**
- US-024 (RBAC) — data scoping to own tickets must be enforced at the API level.
- US-004 (Raise a New Ticket) — tickets must exist before they appear here.

---

### US-007: Add a Comment to an Open Ticket

```
Story Title:  Employee Adds a Comment to Their Open Ticket
Epic:         Ticket Lifecycle
Persona:      Employee (providing updates on an active issue)
Priority:     Should Have
Story Points: 2
```

**User Story**
> As an **employee**,
> I want to **add a comment to my own open ticket**,
> So that **I can provide the IT team with additional information or updates without creating a new ticket**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am viewing my own ticket with status "Open" | I see the ticket detail | I see an "Add Comment" input area at the bottom of the page |
| AC-02 | I type a comment and click Submit | The comment is saved | It appears in the comment thread with my name and the current timestamp |
| AC-03 | I view a ticket with status "Resolved" or "Closed" | The detail page loads | The "Add Comment" input area is not visible |
| AC-04 | I try to submit an empty comment | I click Submit | I see the error: *"Comment cannot be empty"* |
| AC-05 | Multiple comments exist on a ticket | I view them | They are displayed in chronological order (oldest at top, newest at bottom) |
| AC-06 | I add a comment to my ticket | The IT Agent assigned to the ticket views it | The new comment is visible to them in the ticket detail |

**Notes**
- Commenting is restricted to tickets with status "Open" only.
- An employee can only comment on tickets they raised.
- Each comment stores: author name, comment text, and UTC timestamp.

**Dependencies**
- US-004 (Raise a New Ticket) — a ticket must exist before comments can be added.
- US-012 (Update Ticket Status) — status must be "Open" for commenting to be allowed.

---

## Module 3 — Ticket Assignment

---

### US-008: IT Admin Assigns Ticket to an IT Agent

```
Story Title:  Admin Assigns an Unassigned Ticket to an IT Agent
Epic:         Ticket Assignment
Persona:      IT Admin (managing workload distribution)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As an **IT Admin**,
> I want to **assign an unassigned ticket to any IT Agent**,
> So that **work is evenly distributed and every ticket has a clear owner responsible for resolution**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as IT Admin and view the unassigned tickets list | The list loads | I see all tickets that currently have no assigned agent |
| AC-02 | I select an unassigned ticket and click "Assign" | The assignment dialog opens | I see a dropdown listing all available IT Agents |
| AC-03 | I select an agent and confirm the assignment | The action is submitted | The ticket is assigned to that agent and disappears from the unassigned queue |
| AC-04 | I assign a ticket | The assignment is saved | I see the confirmation: *"Ticket assigned to [Agent Name]"* |
| AC-05 | The assignment is completed | I check the agent's queue | The ticket appears in the assigned agent's ticket list immediately |
| AC-06 | An assignment action occurs | I check the audit log | An entry is recorded with: timestamp, admin who assigned, and agent who received the ticket |

**Notes**
- Only IT Admins may assign tickets; IT Agents cannot assign tickets to other agents via this flow.
- A ticket can only be assigned to one agent at a time.
- Assignment is recorded in the audit trail (NFR-04).

**Dependencies**
- US-009 (Flag Unassigned Tickets) — this story is the resolution action for flagged unassigned tickets.
- US-025 (Audit Logging) — every assignment must be audit-logged.
- US-024 (RBAC) — only IT Admins can access the assignment controls.

---

### US-009: Admin Sees Tickets Unassigned Over 30 Minutes

```
Story Title:  Admin Dashboard Flags Long-Unassigned Tickets
Epic:         Ticket Assignment
Persona:      IT Admin (ensuring no ticket is neglected)
Priority:     Should Have
Story Points: 5
```

**User Story**
> As an **IT Admin**,
> I want to **see tickets that have been unassigned for more than 30 minutes highlighted on my dashboard**,
> So that **I can take immediate action to assign neglected tickets and prevent SLA breaches**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | A ticket has been in "Open / Unassigned" state for 30 minutes | I view the admin dashboard | The ticket is visually flagged with a distinct warning indicator (e.g., amber highlight) |
| AC-02 | I see a flagged ticket | I view the ticket card | It shows the label: *"Unassigned for [X] minutes"* |
| AC-03 | Multiple tickets are flagged | I view the flagged section | They are sorted by the longest unassigned duration first |
| AC-04 | I assign a previously flagged ticket | The assignment is saved | The warning indicator is removed from that ticket immediately |
| AC-05 | A ticket is less than 30 minutes old and unassigned | I view the dashboard | No warning flag is shown for that ticket |

**Notes**
- The 30-minute threshold is calculated from ticket creation time or from the time the ticket became unassigned (e.g., after reassignment to an unavailable agent).
- The check runs at least every 5 minutes in alignment with the SLA background job (NFR-03).

**Dependencies**
- US-008 (Assign Ticket) — flagged tickets are resolved by performing an assignment.
- US-020 (Admin Dashboard) — flags surface on the admin dashboard widget.

---

### US-010: IT Agent Self-Assigns an Unassigned Ticket

```
Story Title:  IT Agent Picks Up an Unassigned Ticket from the Queue
Epic:         Ticket Assignment
Persona:      IT Agent (proactively taking on work)
Priority:     Must Have
Story Points: 2
```

**User Story**
> As an **IT Agent**,
> I want to **self-assign an unassigned ticket from the shared queue**,
> So that **I can proactively pick up work without waiting for an admin to distribute it**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as IT Agent and view the unassigned queue | The page loads | I see all tickets with no assigned agent, with an "Assign to Me" button on each |
| AC-02 | I click "Assign to Me" on an unassigned ticket | The action is confirmed | The ticket is assigned to me and moves to "My Assigned Tickets" |
| AC-03 | I self-assign a ticket | I check the unassigned queue | The ticket no longer appears in the unassigned list |
| AC-04 | I self-assign a ticket | The audit log is checked | An entry records: my name, the ticket ID, and the timestamp of self-assignment |
| AC-05 | A ticket has already been assigned by another agent just before I click "Assign to Me" | I click the button | I see the message: *"This ticket has already been assigned"* and the unassigned list refreshes |

**Notes**
- Self-assignment is functionally equivalent to an admin assignment; the same audit trail entry format applies.
- Race condition handling (AC-05) is required to prevent two agents from assigning the same ticket simultaneously.

**Dependencies**
- US-008 (Admin Assigns Ticket) — shares the same assignment mechanism.
- US-025 (Audit Logging) — self-assignment must be logged.

---

### US-011: IT Agent Reassigns Ticket to Another Agent

```
Story Title:  IT Agent Transfers a Ticket to Another Agent with Reason
Epic:         Ticket Assignment
Persona:      IT Agent (escalating or redistributing workload)
Priority:     Should Have
Story Points: 3
```

**User Story**
> As an **IT Agent**,
> I want to **reassign a ticket that is assigned to me to another IT Agent, with a mandatory reason comment**,
> So that **I can transfer tickets outside my expertise to the right person while maintaining full traceability**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am viewing a ticket assigned to me | I click "Reassign" | I see a dropdown of other IT Agents and a mandatory "Reason" text field |
| AC-02 | I select a new agent but leave the reason field empty | I click Submit | I see the error: *"Reassignment reason is required"* |
| AC-03 | I select a new agent and enter a valid reason | I click Submit | The ticket is reassigned to the selected agent |
| AC-04 | The reassignment is completed | I check my queue | The ticket is no longer visible in my assigned tickets |
| AC-05 | The reassignment is completed | The new agent checks their queue | The ticket is visible in their assigned tickets |
| AC-06 | The reassignment is completed | I check the audit log | An entry records: my name, new agent's name, timestamp, and the reason text |
| AC-07 | The new agent views the reassigned ticket | They read the ticket history | The reassignment reason is displayed in the ticket's comment/history section |

**Notes**
- Reassignment transfers full ownership; the original agent loses access to edit the ticket.
- Comment/reason is mandatory (minimum 1 character).
- Reason text is stored as a special system comment in the ticket history.

**Dependencies**
- US-025 (Audit Logging) — reassignment must generate an audit entry.
- US-008 (Assign Ticket) — shares the same underlying assignment infrastructure.

---

## Module 4 — Ticket Resolution

---

### US-012: IT Agent Progresses Ticket Through Status Workflow

```
Story Title:  Agent Updates Ticket Status Through the Resolution Workflow
Epic:         Ticket Resolution
Persona:      IT Agent (resolving an assigned issue)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **IT Agent**,
> I want to **progress a ticket's status through Open → In Progress → Resolved in order**,
> So that **everyone can see where the ticket stands in the resolution process at any time**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am viewing a ticket assigned to me with status "Open" | I click "Start Working" | The ticket status changes to "In Progress" |
| AC-02 | The ticket is "In Progress" | I click "Mark as Resolved" | I am prompted to enter a mandatory resolution note (see US-013) before the status changes |
| AC-03 | I attempt to change status from "Open" directly to "Resolved" | I take that action | The system blocks the transition and shows: *"Ticket must be In Progress before it can be Resolved"* |
| AC-04 | Any status change is saved | I check the audit log | A new entry is recorded with: ticket ID, old status, new status, timestamp, and my name |
| AC-05 | A ticket is "Resolved" | I try to change it back to "Open" or "In Progress" as an agent | The controls for backward transitions are not available to me |
| AC-06 | The status is updated | The employee who raised the ticket views their list | They see the updated status immediately |

**Notes**
- Status workflow is strictly sequential: Open → In Progress → Resolved. No skipping allowed.
- Only the assigned IT Agent can progress the status.
- Status changes are audit-logged per NFR-04.
- Resolved status can only be reversed by the employee (reopen within 24 hours, see US-015).

**Dependencies**
- US-013 (Resolution Note) — resolving a ticket requires a resolution note.
- US-025 (Audit Logging) — status changes must be logged.

---

### US-013: Agent Enters Mandatory Resolution Note

```
Story Title:  Agent Provides a Resolution Note When Closing a Ticket
Epic:         Ticket Resolution
Persona:      IT Agent (documenting the fix)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As an **IT Agent**,
> I want to **enter a mandatory resolution note when marking a ticket as Resolved**,
> So that **there is a clear, permanent record of how the issue was fixed for the employee and for future reference**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I click "Mark as Resolved" on an In Progress ticket | The resolve dialog opens | I see a mandatory "Resolution Note" text field that must be completed before I can confirm |
| AC-02 | I leave the Resolution Note field empty | I click Confirm | I see the error: *"Resolution note is required"* and the ticket remains In Progress |
| AC-03 | I enter a valid resolution note and click Confirm | The action succeeds | The ticket status changes to "Resolved" and the note is saved |
| AC-04 | The resolution note is saved | The employee views the ticket | The resolution note is prominently visible in the ticket detail, showing my name and the resolution timestamp |
| AC-05 | A resolution note has been saved | Anyone attempts to edit it | The note is immutable; editing is not possible |

**Notes**
- Resolution note must contain meaningful text (enforce a minimum of 10 characters on both client and server).
- Resolution note is stored with: resolver's name, resolution timestamp, and note text.
- Once saved, a resolution note cannot be edited or deleted.

**Dependencies**
- US-012 (Status Workflow) — this story is invoked as part of the "Mark as Resolved" step.
- US-014 (Employee Views Resolved Ticket) — the employee reads this note after resolution.

---

### US-014: Employee Views Resolved Ticket and Resolution Note

```
Story Title:  Employee Reviews Resolution Details of a Closed Issue
Epic:         Ticket Resolution
Persona:      Employee (confirming their issue is resolved)
Priority:     Must Have
Story Points: 2
```

**User Story**
> As an **employee**,
> I want to **see when my ticket is resolved and read the resolution note provided by the IT agent**,
> So that **I know my issue has been addressed and understand exactly how it was fixed**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | My ticket has been marked as Resolved by an IT Agent | I view "My Tickets" list | The ticket shows status "Resolved" |
| AC-02 | I click on a resolved ticket | The detail page opens | I see: the IT Agent's name, the resolution timestamp, and the full resolution note |
| AC-03 | I view a resolved ticket within 24 hours of resolution | I see the ticket actions | I see both a "Close Ticket" option and a "Reopen Ticket" option |
| AC-04 | I view a resolved ticket after the 24-hour window | I see the ticket | Its status is "Closed" and neither Reopen nor Close buttons are visible |

**Notes**
- Resolution information is read-only for the employee.
- The 24-hour reopen window is described in US-015.

**Dependencies**
- US-013 (Resolution Note) — note must be written before this story's AC-02 is testable.
- US-015 (Reopen Ticket) — AC-03 links directly to the reopen flow.

---

### US-015: Employee Reopens a Resolved Ticket Within 24 Hours

```
Story Title:  Employee Reopens an Incorrectly Resolved Ticket
Epic:         Ticket Resolution
Persona:      Employee (escalating an unresolved or recurrent issue)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **employee**,
> I want to **reopen a resolved ticket within 24 hours by providing a mandatory reason**,
> So that **I can report when an issue is not actually fixed or has recurred, without creating a duplicate ticket**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | My ticket was resolved less than 24 hours ago | I view the ticket | A "Reopen Ticket" button is visible |
| AC-02 | I click "Reopen Ticket" | A dialog appears | I am required to enter a reason before I can submit |
| AC-03 | I leave the reason field empty | I click Submit | I see the error: *"Reopen reason is required"* |
| AC-04 | I enter a valid reason and submit | The action succeeds | The ticket status changes back to "Open" |
| AC-05 | The ticket is reopened | I check the agent's queue | The ticket reappears in the originally assigned agent's queue (or the unassigned queue if that agent is unavailable) |
| AC-06 | My ticket was resolved more than 24 hours ago | I view the ticket | The "Reopen Ticket" button is not visible |
| AC-07 | Exactly 24 hours pass after a ticket is resolved and it has not been reopened | A background check runs | The ticket status automatically changes to "Closed" |
| AC-08 | I reopen a ticket | The audit log is checked | An entry records: my name, reopen reason, and timestamp |

**Notes**
- The 24-hour window is calculated from the exact resolution timestamp.
- Once "Closed", a ticket cannot be reopened by anyone.
- Auto-close runs in the same background job as the SLA check (every 5 minutes, NFR-03).

**Dependencies**
- US-014 (View Resolved Ticket) — the reopen button is surfaced on the resolved ticket detail view.
- US-017 (SLA Timer) — background job timing is shared.

---

### US-016: IT Admin or Employee Deletes a Ticket

```
Story Title:  Authorized User Permanently Deletes a Ticket
Epic:         Ticket Resolution
Persona:      IT Admin or Employee (removing erroneous tickets)
Priority:     Could Have
Story Points: 2
```

**User Story**
> As an **IT Admin or the employee who raised the ticket**,
> I want to **permanently delete a ticket after confirmation**,
> So that **duplicate, spam, or mistakenly created tickets can be removed and the queue stays clean**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as IT Admin and view any ticket | The detail page loads | I see a "Delete" option |
| AC-02 | I am logged in as Employee and view my own ticket | The detail page loads | I see a "Delete" option |
| AC-03 | I am logged in as IT Agent and view a ticket | The detail page loads | I do NOT see a "Delete" option |
| AC-04 | I click "Delete" | A confirmation dialog appears | I must explicitly confirm by clicking a "Confirm Delete" button before anything is deleted |
| AC-05 | I confirm the deletion | The action completes | The ticket is permanently removed from the system and no longer appears in any list |
| AC-06 | A deletion occurs | The audit log is checked | An entry is recorded with: who deleted it, when, and a snapshot of the ticket's key details |

**Notes**
- Deletion is permanent and irreversible; there is no recycle bin or soft-delete.
- The audit log entry preserves enough ticket detail (ID, title, creator) to reconstruct context.
- IT Agents are explicitly excluded from delete permissions per FR-17.

**Dependencies**
- US-025 (Audit Logging) — deletion must be logged before the record is destroyed.

---

## Module 5 — SLA Tracking

---

### US-017: System Enforces Priority-Based SLA Targets

```
Story Title:  SLA Timer Starts at Ticket Creation Based on Priority
Epic:         SLA Management
Persona:      IT Admin (enforcing resolution standards)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **IT Admin**,
> I want to **have SLA targets automatically set and timed based on ticket priority (P1=2h, P2=4h, P3=8h) from the moment a ticket is created**,
> So that **the IT team is held accountable to agreed resolution timeframes and breaches are detected automatically**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | A ticket is created with priority P1 | I view the ticket | The SLA target is shown as 2 hours from the creation timestamp |
| AC-02 | A ticket is created with priority P2 | I view the ticket | The SLA target is shown as 4 hours from the creation timestamp |
| AC-03 | A ticket is created with priority P3 | I view the ticket | The SLA target is shown as 8 hours from the creation timestamp |
| AC-04 | I view any ticket | The SLA panel renders | I see: SLA target time, elapsed time, and time remaining |
| AC-05 | A ticket is within 20% of its SLA deadline | I view the dashboard or ticket | It is highlighted with a "SLA Warning" indicator |
| AC-06 | A ticket is marked as Resolved | I check the SLA timer | The timer stops at the resolution timestamp and displays the final elapsed time |

**Notes**
- SLA is calculated in absolute wall-clock time, not business hours (per BRD assumption 6.2).
- SLA timer stops when the ticket reaches "Resolved" status.
- If a ticket is reopened (US-015), the SLA behaviour after reopening should be clarified with the product owner (flagged as a gap).

**Dependencies**
- US-004 (Raise a New Ticket) — SLA clock starts at ticket creation.
- US-018 (Flag SLA Breached Tickets) — breach logic builds on this timer.

---

### US-018: Dashboard Flags SLA-Breached Tickets

```
Story Title:  Admin Sees SLA-Breached Tickets Highlighted on Dashboard
Epic:         SLA Management
Persona:      IT Admin (escalating overdue tickets)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **IT Admin**,
> I want to **see tickets automatically flagged as "SLA Breached" once they exceed their resolution target time**,
> So that **I can immediately identify and escalate tickets that are taking too long to resolve**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | A ticket's elapsed time exceeds its SLA target | The background SLA check runs | The ticket is automatically marked as "SLA Breached" |
| AC-02 | I view the IT Admin dashboard | SLA-breached tickets exist | They are displayed in a distinct section with a red or alert-style visual indicator |
| AC-03 | I click on a breached ticket | The detail page opens | I see: "SLA Breached", the target time, and how much overtime has elapsed (e.g., *"Breached by 1h 15m"*) |
| AC-04 | A ticket is resolved before its SLA deadline | I view its SLA status | It shows "SLA Met" |
| AC-05 | The SLA background job runs | I observe its frequency | It executes at least once every 5 minutes (NFR-03) |
| AC-06 | A ticket is flagged as SLA Breached | It is subsequently resolved | The "SLA Breached" flag remains; it is not retroactively cleared by resolution |

**Notes**
- SLA breach status is permanent once set (AC-06).
- The background job can be scheduled or triggered on-demand on page load (per BRD NFR-03).

**Dependencies**
- US-017 (SLA Timer) — breach detection depends on the running SLA timer.
- US-020 (Admin Dashboard) — breached tickets surface on the dashboard widget.

---

### US-019: Admin Views SLA Breach Count by Category and Priority

```
Story Title:  Admin Reviews SLA Breach Analytics Grouped by Category and Priority
Epic:         SLA Management
Persona:      IT Admin (identifying systemic performance gaps)
Priority:     Should Have
Story Points: 3
```

**User Story**
> As an **IT Admin**,
> I want to **view a count of SLA-breached tickets broken down by category and priority**,
> So that **I can identify patterns, target training efforts, and understand where the IT team is struggling**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am on the IT Admin dashboard | I view the SLA analytics section | I see a table or chart showing breach counts across four categories: Hardware, Software, Network, Access |
| AC-02 | I view the same section | The data is rendered | I also see breach counts broken down by priority: P1, P2, P3 |
| AC-03 | I view the analytics matrix | It renders | I see a Category × Priority grid (4 columns × 3 rows) with the breach count in each cell |
| AC-04 | No SLA breaches have occurred | I view the section | All counts display as "0" |
| AC-05 | I click on a specific cell in the breach matrix | I select, for example, Hardware × P1 | I am taken to a filtered ticket list showing only the breached tickets matching that category and priority |

**Notes**
- Data reflects current/active breaches per FR-21 scope.
- Counts should refresh in near-real-time alongside the SLA check job.

**Dependencies**
- US-018 (Flag SLA Breached Tickets) — counts are derived from flagged tickets.
- US-020 (Admin Dashboard) — this analytics widget lives on the admin dashboard.

---

## Module 6 — Reports & Dashboard

---

### US-020: IT Admin Views Operational Dashboard

```
Story Title:  IT Admin Monitors Real-Time Helpdesk Overview on Dashboard
Epic:         Reporting & Dashboard
Persona:      IT Admin (managing overall helpdesk performance)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **IT Admin**,
> I want to **see a dashboard with four live metrics — open tickets, in-progress, resolved today, and SLA breached count**,
> So that **I have an at-a-glance view of the helpdesk's current state and can respond quickly to issues**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as IT Admin and navigate to the dashboard | The page loads | I see four clearly labelled metric cards: Open Tickets, In Progress, Resolved Today, SLA Breached |
| AC-02 | I view the "Resolved Today" card | The metric is calculated | It counts only tickets whose status changed to "Resolved" within the current calendar day |
| AC-03 | I click on any metric card | I select, for example, "In Progress" | I am taken to a filtered ticket list showing only tickets matching that metric |
| AC-04 | The dashboard loads | I observe the load time | It renders within 1 second (NFR-01) |
| AC-05 | A ticket is created or its status changes | I view the dashboard | The relevant metric card updates to reflect the change (near real-time) |

**Notes**
- "Today" is based on the server's local calendar date (00:00–23:59).
- Dashboard data should refresh without requiring a full page reload (polling or server-sent update acceptable).

**Dependencies**
- US-018 (SLA Breach Flag) — SLA Breached count reads from flagged ticket data.
- US-019 (SLA Breach by Category) — the SLA widget on this dashboard includes the category breakdown.
- US-009 (Flag Unassigned Tickets) — unassigned-over-30-min warnings surface here.

---

### US-021: IT Agent Views Assigned Tickets Grouped by Status

```
Story Title:  IT Agent Reviews Personal Queue Organised by Status
Epic:         Reporting & Dashboard
Persona:      IT Agent (managing and prioritising daily workload)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As an **IT Agent**,
> I want to **see only the tickets assigned to me, grouped by status (Open, In Progress, Resolved)**,
> So that **I can prioritise what needs attention and quickly navigate to any active issue**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as IT Agent and open my dashboard | The page loads | I see only tickets assigned to me — no other agents' tickets |
| AC-02 | My assigned tickets span multiple statuses | I view the dashboard | Tickets are organised into clearly separated groups/sections: Open, In Progress, Resolved |
| AC-03 | I have no tickets in a particular status group | I view that section | It displays: *"No tickets in this status"* |
| AC-04 | I click on a ticket from any status group | The detail page opens | I can view full ticket details and take status-update actions on it |
| AC-05 | My ticket list loads | I observe load time | It renders within 1 second (NFR-01) |

**Notes**
- Data scoping to assigned tickets only is enforced at the API level (NFR-02).
- The unassigned queue (for self-assignment) is a separate view, not part of this grouped dashboard.

**Dependencies**
- US-024 (RBAC) — only assigned tickets must be visible to the agent.
- US-010 (Self-Assign) — unassigned tickets are accessible from a separate queue page.

---

### US-022: IT Admin Generates Weekly Summary Report

```
Story Title:  Admin Views Weekly Helpdesk Performance Summary in Dashboard
Epic:         Reporting & Dashboard
Persona:      IT Admin (reporting on team performance)
Priority:     Should Have
Story Points: 8
```

**User Story**
> As an **IT Admin**,
> I want to **view a weekly summary report showing total tickets created, total resolved, average resolution time, and SLA breach count by category**,
> So that **I can assess team performance, spot trends, and identify areas that need improvement**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I navigate to the Weekly Summary section of the admin dashboard | The section loads | I see a report defaulting to the current week (Monday–Sunday) |
| AC-02 | I view the report | The data is rendered | I see: Total Tickets Created, Total Tickets Resolved, Average Resolution Time (in hours and minutes), SLA Breach Count by Category |
| AC-03 | Average resolution time is calculated | I verify the logic | It is computed only from tickets that have reached "Resolved" status during the selected period |
| AC-04 | I view breach count by category | The breakdown renders | I see individual counts for Hardware, Software, Network, and Access |
| AC-05 | I select a different date range using the date picker | I change to a previous week | The report refreshes to show data for that selected week |
| AC-06 | No tickets were created in the selected period | I view the report | All counts display as "0" and average resolution time shows "N/A" |
| AC-07 | I view the report | I look for an export button | There is no file export option — the report is display-only (per FR-24) |

**Notes**
- "Week" is defined as Monday 00:00 to Sunday 23:59.
- Average resolution time should exclude tickets that are still Open or In Progress.
- No CSV/PDF export; dashboard display only (explicitly out of scope per BRD).

**Dependencies**
- US-018 (SLA Breach Flag) — weekly breach counts are sourced from flagged tickets.
- US-020 (Admin Dashboard) — this report is a section within the admin dashboard view.

---

### US-023: Employee Tracks Ticket Progress via Status Tracker

```
Story Title:  Employee Monitors Ticket Lifecycle via Read-Only Visual Tracker
Epic:         Reporting & Dashboard
Persona:      Employee (checking progress without contacting IT)
Priority:     Should Have
Story Points: 3
```

**User Story**
> As an **employee**,
> I want to **see a read-only visual status tracker on my ticket showing each lifecycle stage and when it was reached**,
> So that **I can understand exactly where my ticket is in the process without having to contact the IT team**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I open any of my tickets | The detail page loads | I see a visual step-tracker displaying all four stages: Open → In Progress → Resolved → Closed |
| AC-02 | My ticket is currently "In Progress" | I view the tracker | "Open" is marked as complete with its timestamp; "In Progress" is highlighted as active; "Resolved" and "Closed" are greyed out |
| AC-03 | A stage has been completed | I view that stage in the tracker | The transition timestamp is displayed underneath the stage label |
| AC-04 | I view the status tracker | I try to click a stage to change status | No action occurs — the tracker is entirely read-only |
| AC-05 | My ticket reaches "Closed" status | I view the tracker | All four stages are marked as complete, each with their respective timestamps |

**Notes**
- Tracker is strictly read-only for employees; status changes can only be made by agents via the proper workflow.
- Timestamps should be displayed in local time with date and time (e.g., *"Jun 30, 2026 14:32"*).

**Dependencies**
- US-012 (Status Workflow) — timestamps come from status transition events logged by the agent.
- US-025 (Audit Logging) — transition timestamps are sourced from the audit log entries.

---

## Non-Functional Requirements

---

### US-024: Role-Based Access Control

```
Story Title:  System Enforces Role-Based Data and Feature Access
Epic:         Security & Compliance
Persona:      System (all authenticated users)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As a **system owner**,
> I want to **enforce role-based access control so that Employees see only their own data, IT Agents see only their assigned queue, and IT Admins have full access**,
> So that **data privacy is maintained and users are never exposed to information they are not authorised to see**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | I am logged in as Employee | I access the My Tickets page | I see only tickets I raised — no other user's tickets |
| AC-02 | I am logged in as IT Agent | I access the system | I see only tickets assigned to me and the unassigned queue |
| AC-03 | I am logged in as IT Admin | I access the system | I can view all tickets, all agents' queues, and the admin dashboard |
| AC-04 | I am logged in as Employee and manually navigate to the admin dashboard URL | I attempt access | I receive an "Access Denied" response and am redirected to my own dashboard |
| AC-05 | Any user tries to access a ticket they do not have permission to view via direct URL | The request is made | The API returns HTTP 403 Forbidden and no ticket data is exposed |

**Notes**
- RBAC must be enforced at both the UI routing level and the API/backend level.
- Bypassing front-end restrictions via direct API calls must still result in 403 responses.

**Dependencies**
- US-002 (Login) — role is established at login and governs all subsequent access.
- All module stories — RBAC constraints apply across the entire application.

---

### US-025: Immutable Audit Logging for All Ticket Changes

```
Story Title:  System Records an Immutable Audit Trail for Every Ticket Action
Epic:         Security & Compliance
Persona:      IT Admin (reviewing accountability and change history)
Priority:     Must Have
Story Points: 5
```

**User Story**
> As an **IT Admin**,
> I want to **have every ticket status change, assignment, and deletion automatically audit-logged with a timestamp and the actor's identity**,
> So that **there is complete, tamper-proof traceability for all actions taken on any ticket**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | Any ticket status change occurs | The change is saved | An audit entry is created with: ticket ID, actor name, old status, new status, and UTC timestamp |
| AC-02 | A ticket is assigned or reassigned | The assignment is saved | An audit entry records: assigner name, assignee name, timestamp, and reason (for reassignment) |
| AC-03 | A ticket is deleted | The deletion is executed | An audit entry is created first, before the record is removed, capturing: actor, timestamp, and ticket summary |
| AC-04 | I am logged in as IT Admin and view a ticket's history | The history panel renders | I see all audit log entries for that ticket in chronological order |
| AC-05 | Any audit log entry exists | I try to edit or delete it via the UI or API | The system rejects the operation — audit logs are immutable |

**Notes**
- Audit entries are append-only; updates and deletes to the audit table are blocked at the database/service layer.
- All timestamps are stored in UTC.

**Dependencies**
- US-008, US-010, US-011 (Assignment stories) — each triggers audit entries.
- US-012, US-013, US-015, US-016 (Resolution stories) — each triggers audit entries.

---

### US-026: System Generates Unique Sequential Ticket Numbers

```
Story Title:  Ticket Numbers Are Unique, Sequential, and Never Reused
Epic:         Security & Compliance
Persona:      System (all users referencing tickets)
Priority:     Must Have
Story Points: 3
```

**User Story**
> As a **system owner**,
> I want to **ensure every ticket is assigned a unique, sequentially incrementing number in the format TKT-XXXX**,
> So that **tickets can be unambiguously referenced by any stakeholder, and duplicates or gaps are never introduced**.

**✓ Acceptance Criteria**

| # | Given | When | Then |
|---|-------|------|------|
| AC-01 | A new ticket is created | The ticket number is generated | It follows the format `TKT-XXXX` where XXXX is zero-padded (e.g., TKT-0001) |
| AC-02 | Multiple tickets are created sequentially | I view their numbers | Each number is unique and increments by 1 with no gaps under normal conditions |
| AC-03 | Two tickets are submitted concurrently | Both are created | Each receives a different, unique number — no duplicates are generated |
| AC-04 | A ticket is deleted | A new ticket is subsequently created | The deleted ticket's number is NOT reused; the sequence continues from the next unused number |
| AC-05 | I search for a ticket by number "TKT-0001" | Results are returned | Exactly one ticket is found, or none if it was deleted |

**Notes**
- Ticket number generation must be thread-safe (e.g., database auto-increment or atomic sequence).
- Ticket numbers are immutable once assigned.
- Deleted ticket numbers are retired permanently from the sequence.

**Dependencies**
- US-004 (Raise a New Ticket) — ticket number generation is triggered at ticket creation.

---

## Summary

| # | User Story | Module | Priority | Story Points | Related FR/NFR |
|---|-----------|--------|----------|-------------|----------------|
| US-001 | Employee Self-Registration | User Management | Must Have | 5 | FR-01 |
| US-002 | Login with Email and Mock OTP | User Management | Must Have | 3 | FR-02 |
| US-003 | Update User Profile | User Management | Should Have | 2 | FR-03 |
| US-004 | Raise a New IT Ticket | Ticket Creation | Must Have | 5 | FR-04, FR-05 |
| US-005 | Attach a Text Note to a Ticket | Ticket Creation | Should Have | 2 | FR-06 |
| US-006 | View My Raised Tickets | Ticket Creation | Must Have | 3 | FR-07 |
| US-007 | Add a Comment to an Open Ticket | Ticket Creation | Should Have | 2 | FR-08 |
| US-008 | IT Admin Assigns Ticket to an IT Agent | Ticket Assignment | Must Have | 3 | FR-09 |
| US-009 | Admin Sees Tickets Unassigned Over 30 Minutes | Ticket Assignment | Should Have | 5 | FR-10 |
| US-010 | IT Agent Self-Assigns an Unassigned Ticket | Ticket Assignment | Must Have | 2 | FR-11 |
| US-011 | IT Agent Reassigns Ticket to Another Agent | Ticket Assignment | Should Have | 3 | FR-12 |
| US-012 | Agent Progresses Ticket Through Status Workflow | Ticket Resolution | Must Have | 5 | FR-13 |
| US-013 | Agent Enters Mandatory Resolution Note | Ticket Resolution | Must Have | 3 | FR-14 |
| US-014 | Employee Views Resolved Ticket and Resolution Note | Ticket Resolution | Must Have | 2 | FR-15 |
| US-015 | Employee Reopens a Resolved Ticket Within 24 Hours | Ticket Resolution | Must Have | 5 | FR-16 |
| US-016 | IT Admin or Employee Deletes a Ticket | Ticket Resolution | Could Have | 2 | FR-17 |
| US-017 | System Enforces Priority-Based SLA Targets | SLA Tracking | Must Have | 5 | FR-18, FR-19 |
| US-018 | Dashboard Flags SLA-Breached Tickets | SLA Tracking | Must Have | 5 | FR-20 |
| US-019 | Admin Views SLA Breach Count by Category and Priority | SLA Tracking | Should Have | 3 | FR-21 |
| US-020 | IT Admin Views Operational Dashboard | Reports & Dashboard | Must Have | 5 | FR-22 |
| US-021 | IT Agent Views Assigned Tickets Grouped by Status | Reports & Dashboard | Must Have | 3 | FR-23 |
| US-022 | IT Admin Generates Weekly Summary Report | Reports & Dashboard | Should Have | 8 | FR-24 |
| US-023 | Employee Tracks Ticket Progress via Status Tracker | Reports & Dashboard | Should Have | 3 | FR-25 |
| US-024 | Role-Based Access Control | Non-Functional | Must Have | 5 | NFR-02 |
| US-025 | Immutable Audit Logging for All Ticket Changes | Non-Functional | Must Have | 5 | NFR-04 |
| US-026 | System Generates Unique Sequential Ticket Numbers | Non-Functional | Must Have | 3 | NFR-05 |

**Total Story Points**: 97
**Total User Stories**: 26
**Modules Covered**: 6 functional + 1 NFR

### MoSCoW Distribution
| Priority | Count | Story Points |
|----------|-------|-------------|
| Must Have | 17 | 69 |
| Should Have | 8 | 25 |
| Could Have | 1 | 3 |
| Won't Have | 0 | 0 |

---

## Glossary

| Term | Definition |
|------|-----------|
| **Employee** | End user who raises IT tickets via the self-service portal |
| **IT Agent** | Technical staff member responsible for resolving assigned tickets |
| **IT Admin** | Administrator with full system visibility and management controls |
| **SLA** | Service Level Agreement — the maximum target time for ticket resolution |
| **P1 / P2 / P3** | Ticket priority levels; P1 is the most critical (2h SLA), P3 is least urgent (8h SLA) |
| **TKT-XXXX** | Ticket number format; XXXX is a zero-padded sequential integer |
| **INVEST** | Independent, Negotiable, Valuable, Estimable, Small, Testable — user story quality model |
| **MoSCoW** | Must Have / Should Have / Could Have / Won't Have — prioritisation framework |

**Status Values**

| Status | Meaning |
|--------|---------|
| Open | Ticket created; awaiting agent action |
| In Progress | Assigned agent is actively working the issue |
| Resolved | Agent has fixed the issue and provided a resolution note |
| Closed | Resolved ticket for which the 24-hour reopen window has expired |

---

*End of User Stories Document — DeskFlow v2.0*
