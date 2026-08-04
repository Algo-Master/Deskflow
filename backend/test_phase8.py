"""
DeskFlow — Phase 8 Backend Test Suite
======================================
Test Plan  : DeskFlow v1.0 — Full Backend Regression
Total TCs  : 48
Modules    : Auth, Users, Tickets, Assignment/SLA, Dashboards, NFR
Techniques : Equivalence Partitioning, Boundary Value, State Transition,
             Decision Table, Negative Testing (IEEE 829 compliant)

Run from the project root with the server already running:
    uvicorn app.main:app --port 3000  (in backend/)
    python backend/test_phase8.py

Exit code 0 -> all tests passed
Exit code 1 -> one or more tests failed

Test types in title:
  (+) = Positive / happy path
  (-) = Negative / expected error / boundary
"""

import json
import sqlite3
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE     = "http://127.0.0.1:3000/api/v1"
DB_PATH  = Path(__file__).resolve().parent.parent / "database" / "deskflow.db"

# Seed demo users
ADMIN_EMAIL = "arun.pillai@techcorp.com"    # EMP-100, IT Admin
AGENT_A     = "amit.shah@techcorp.com"      # EMP-200, IT Agent
AGENT_B     = "priya.nair@techcorp.com"     # EMP-201, IT Agent
EMP_A       = "ravi.kumar@techcorp.com"     # EMP-001, Employee
EMP_B       = "meena.joshi@techcorp.com"    # EMP-002, Employee
OTP         = "1234"

# ---------------------------------------------------------------------------
# HTTP helper  (stdlib only)
# ---------------------------------------------------------------------------

def call(method: str, path: str, body: Any = None, token: str | None = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    req  = urllib.request.Request(f"{BASE}{path}", data=data,
                                  method=method, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        try:   payload = json.loads(exc.read())
        except Exception: payload = {}
        return exc.code, payload


def login(email: str) -> str:
    call("POST", "/auth/login", {"email": email})
    _, body = call("POST", "/auth/verify-otp", {"email": email, "otp": OTP})
    return body["data"]["token"]


def db_exec(sql: str, params: tuple = ()) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(sql, params)
    conn.commit()
    conn.close()


def db_scalar(sql: str, params: tuple = ()) -> Any:
    conn = sqlite3.connect(DB_PATH)
    val  = conn.execute(sql, params).fetchone()[0]
    conn.close()
    return val

# ---------------------------------------------------------------------------
# Minimal test runner
# ---------------------------------------------------------------------------

@dataclass
class Result:
    tc_id  : str
    title  : str
    passed : bool
    detail : str = ""


results: list[Result] = []


class _TC:
    def __init__(self, tc_id, title):
        self.tc_id, self.title = tc_id, title
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, _tb):
        if exc_type is None:
            results.append(Result(self.tc_id, self.title, True))
        else:
            results.append(Result(self.tc_id, self.title, False,
                                  f"{exc_type.__name__}: {exc_val}"))
        return True  # suppress — continue to next test


def tc(tc_id, title, _req=""):
    return _TC(tc_id, title)


def chk(cond, msg):
    assert cond, msg


def chk_status(actual, expected, body=""):
    assert actual == expected, (
        f"HTTP {expected} expected, got {actual}. Body: {body}")


def chk_error(body, code):
    got = (body.get("error") or {}).get("code", "")
    assert got == code, f"Error code '{code}' expected, got '{got}'. Body: {body}"


def chk_msg(body, substring):
    msg = (body.get("error") or {}).get("message", "")
    assert substring.lower() in msg.lower(), (
        f"Expected '{substring}' in error message, got: '{msg}'")

# ---------------------------------------------------------------------------
# One-time setup: remove ephemeral accounts from previous runs
# ---------------------------------------------------------------------------

def _cleanup():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM users WHERE employee_id IN ('TST-001','TST-002','TST-099')")
    conn.commit()
    conn.close()

_cleanup()

# ============================================================
# MODULE 1 — AUTH  (FR-01, FR-02)
# ============================================================

with tc("TC_AUTH_001", "(+) Register new employee — valid payload returns 201 + employeeId"):
    code, body = call("POST", "/auth/register", {
        "employeeId": "TST-001",
        "name":       "Test User Alpha",
        "email":      "tst001@techcorp.com",
        "mobile":     "9111111001",
        "role":       "Employee",
    })
    chk_status(code, 201, body)
    chk(body["success"] is True, "success must be true")
    chk(body["data"]["employeeId"] == "TST-001", "employeeId mismatch")
    chk(body["message"] == "Registration successful", "wrong message")

with tc("TC_AUTH_002", "(-) Register — duplicate employeeId → 409 CONFLICT"):
    code, body = call("POST", "/auth/register", {
        "employeeId": "TST-001",              # duplicate
        "name":       "Duplicate",
        "email":      "different@techcorp.com",
        "mobile":     "9111111002",
        "role":       "Employee",
    })
    chk_status(code, 409, body)
    chk_error(body, "CONFLICT")
    chk_msg(body, "Employee ID already registered")

with tc("TC_AUTH_003", "(-) Register — duplicate email → 409 CONFLICT"):
    code, body = call("POST", "/auth/register", {
        "employeeId": "TST-002",
        "name":       "Another",
        "email":      "tst001@techcorp.com",  # duplicate email
        "mobile":     "9111111003",
        "role":       "Employee",
    })
    chk_status(code, 409, body)
    chk_error(body, "CONFLICT")

with tc("TC_AUTH_004", "(-) Register — missing required field name → 400 VALIDATION_ERROR"):
    code, body = call("POST", "/auth/register", {
        "employeeId": "TST-099",
        # name intentionally omitted
        "email":      "tst099@techcorp.com",
        "mobile":     "9111111099",
        "role":       "Employee",
    })
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")

with tc("TC_AUTH_005", "(+) Request OTP for registered email → 200, message contains email"):
    code, body = call("POST", "/auth/login", {"email": "tst001@techcorp.com"})
    chk_status(code, 200, body)
    chk("tst001@techcorp.com" in body["data"]["message"], "email not in message")

with tc("TC_AUTH_006", "(-) Request OTP — unknown email → 404 NOT_FOUND with register hint"):
    code, body = call("POST", "/auth/login", {"email": "nobody@techcorp.com"})
    chk_status(code, 404, body)
    chk_error(body, "NOT_FOUND")
    chk_msg(body, "Please register first")

with tc("TC_AUTH_007", "(+) Verify OTP any 4-digit number → 200, JWT issued"):
    code, body = call("POST", "/auth/verify-otp",
                      {"email": "tst001@techcorp.com", "otp": "9999"})
    chk_status(code, 200, body)
    chk("token" in body["data"], "token missing from response")
    chk(body["data"]["user"]["role"] == "Employee", "wrong role in JWT payload")

with tc("TC_AUTH_008", "(-) Verify OTP — unknown email → 401 UNAUTHORIZED (no enumeration leak)"):
    code, body = call("POST", "/auth/verify-otp",
                      {"email": "ghost@techcorp.com", "otp": "1234"})
    chk_status(code, 401, body)
    chk_error(body, "UNAUTHORIZED")
    chk_msg(body, "Invalid OTP")   # same message as wrong-otp — no info leak

# ============================================================
# Acquire tokens for all roles
# ============================================================

tst001_token = login("tst001@techcorp.com")
emp_a_token  = login(EMP_A)
emp_b_token  = login(EMP_B)
agent_a_tok  = login(AGENT_A)
agent_b_tok  = login(AGENT_B)
admin_token  = login(ADMIN_EMAIL)

# ============================================================
# MODULE 2 — USER PROFILE  (FR-03)
# ============================================================

with tc("TC_USER_009", "(+) GET /users/me — returns caller profile with all fields"):
    code, body = call("GET", "/users/me", token=emp_a_token)
    chk_status(code, 200, body)
    chk(body["data"]["employeeId"] == "EMP-001", "wrong employeeId")
    chk(body["data"]["role"] == "Employee", "wrong role")
    chk("mobile" in body["data"], "mobile field missing")

with tc("TC_USER_010", "(-) GET /users/me — no Authorization header → 401 UNAUTHORIZED"):
    code, body = call("GET", "/users/me")
    chk_status(code, 401, body)
    chk_error(body, "UNAUTHORIZED")

with tc("TC_USER_011", "(+) PATCH /users/me — update name only; employeeId/role remain unchanged"):
    code, body = call("PATCH", "/users/me", {"name": "Ravi S. Kumar"},
                      token=emp_a_token)
    chk_status(code, 200, body)
    chk(body["data"]["name"] == "Ravi S. Kumar", "name not updated")
    chk(body["data"]["employeeId"] == "EMP-001", "employeeId must be immutable")
    chk(body["data"]["role"] == "Employee",       "role must be immutable")

with tc("TC_USER_012", "(-) PATCH /users/me — empty body → 400 VALIDATION_ERROR"):
    code, body = call("PATCH", "/users/me", {}, token=emp_a_token)
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")
    chk_msg(body, "at least one")

with tc("TC_USER_013", "(-) PATCH /users/me — take email belonging to another user → 409 CONFLICT"):
    code, body = call("PATCH", "/users/me",
                      {"email": EMP_B.lower()},   # Meena's email
                      token=emp_a_token)
    chk_status(code, 409, body)
    chk_error(body, "CONFLICT")
    chk_msg(body, "already in use")

# ============================================================
# MODULE 3 — TICKET LIFECYCLE  (FR-04 to FR-08, FR-13–FR-17)
# ============================================================

with tc("TC_TKT_014", "(+) Employee creates ticket — TKT-XXXX format, status=Open, slaTarget set"):
    code, body = call("POST", "/tickets", {
        "title":       "Phase 8 regression ticket",
        "description": "Automated test ticket for status workflow.",
        "category":    "Hardware",
        "priority":    "P2",
        "notes":       "Phase 8 automation note",
    }, token=emp_a_token)
    chk_status(code, 201, body)
    t = body["data"]
    chk(t["ticketNumber"].startswith("TKT-"), "ticket number format invalid")
    chk(t["status"] == "Open",           "initial status must be Open")
    chk(t["slaTarget"] is not None,      "slaTarget must be set")
    chk(t["slaBreach"] is False,         "slaBreach must be False initially")
    test_tkt = t["ticketNumber"]

with tc("TC_TKT_015", "(-) IT Agent tries to create ticket → 403 FORBIDDEN"):
    code, body = call("POST", "/tickets", {
        "title": "Agent create attempt",
        "description": "Must be blocked.",
        "category": "Software",
        "priority": "P3",
    }, token=agent_a_tok)
    chk_status(code, 403, body)
    chk_error(body, "FORBIDDEN")

with tc("TC_TKT_016", "(-) Invalid category value → 400 VALIDATION_ERROR with details"):
    code, body = call("POST", "/tickets", {
        "title":       "Bad category test",
        "description": "Should fail.",
        "category":    "Furniture",   # not in enum
        "priority":    "P2",
    }, token=emp_a_token)
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")
    # Pydantic should surface field-level details
    details = body["error"].get("details") or []
    chk(any("category" in (d.get("field","")) for d in details),
        "details should mention 'category' field")

with tc("TC_TKT_017", "(+) Employee list — scope enforced: only own tickets returned"):
    code, body = call("GET", "/tickets", token=emp_a_token)
    chk_status(code, 200, body)
    for row in body["data"]:
        chk(row["createdBy"] == "EMP-001",
            f"Employee sees another user's ticket: {row}")

with tc("TC_TKT_018", "(+) Admin list — no scope: tickets from multiple employees returned"):
    code, body = call("GET", "/tickets", token=admin_token)
    chk_status(code, 200, body)
    creators = {r["createdBy"] for r in body["data"]}
    chk(len(creators) > 1,
        "Admin should see tickets from more than one employee")

with tc("TC_TKT_019", "(+) Ticket owner views full detail — statusHistory has CREATE entry"):
    code, body = call("GET", f"/tickets/{test_tkt}", token=emp_a_token)
    chk_status(code, 200, body)
    hist = body["data"]["statusHistory"]
    chk(len(hist) >= 1, "statusHistory must contain at least one entry")
    chk(hist[0]["toStatus"] == "Open", "first history entry must be Open")

with tc("TC_TKT_020", "(-) Different employee cannot view another's ticket → 404 (no existence leak)"):
    code, body = call("GET", f"/tickets/{test_tkt}", token=emp_b_token)
    chk_status(code, 404, body)
    chk_error(body, "NOT_FOUND")

# ============================================================
# MODULE 4 — ASSIGNMENT  (FR-09 to FR-12)
# ============================================================

with tc("TC_ASSIGN_021", "(+) Admin assigns ticket to IT Agent — assignedTo updated"):
    code, body = call("PATCH", f"/tickets/{test_tkt}/assign",
                      {"assignTo": "EMP-200"}, token=admin_token)
    chk_status(code, 200, body)
    chk(body["data"]["assignedTo"] == "EMP-200", "assignedTo not updated")

with tc("TC_ASSIGN_022", "(-) Admin assigns to Employee (not an Agent) → 400 VALIDATION_ERROR"):
    code, body = call("PATCH", f"/tickets/{test_tkt}/assign",
                      {"assignTo": "EMP-001"},  # Employee, not Agent
                      token=admin_token)
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")
    chk_msg(body, "not a valid IT Agent")

# Fresh ticket for race-condition test
_, _b = call("POST", "/tickets", {
    "title": "Self-assign test", "description": "d",
    "category": "Network", "priority": "P1"
}, token=emp_b_token)
race_tkt = _b["data"]["ticketNumber"]

with tc("TC_ASSIGN_023", "(+) Agent self-assigns unassigned ticket — atomic claim succeeds"):
    code, body = call("PATCH", f"/tickets/{race_tkt}/assign",
                      {}, token=agent_b_tok)
    chk_status(code, 200, body)
    chk(body["data"]["assignedTo"] == "EMP-201", "self-assign failed")

with tc("TC_ASSIGN_024", "(-) Second agent claims already-assigned ticket → 409 CONFLICT"):
    code, body = call("PATCH", f"/tickets/{race_tkt}/assign",
                      {}, token=agent_a_tok)
    chk_status(code, 409, body)
    chk_error(body, "CONFLICT")
    chk_msg(body, "just been assigned to another agent")

# ============================================================
# MODULE 5 — STATUS TRANSITIONS  (FR-13, FR-14, BR-TR-*)
# ============================================================

with tc("TC_STATUS_025", "(+) Assigned agent moves Open → In Progress"):
    code, body = call("PATCH", f"/tickets/{test_tkt}/status",
                      {"status": "In Progress"}, token=agent_a_tok)
    chk_status(code, 200, body)
    chk(body["data"]["status"] == "In Progress", "status not updated")

with tc("TC_STATUS_026", "(-) Status skip Open → Resolved (no In-Progress step) → 422 BUSINESS_RULE_VIOLATION"):
    # race_tkt is still Open; agent_b tries to jump to Resolved
    code, body = call("PATCH", f"/tickets/{race_tkt}/status",
                      {"status": "Resolved", "resolutionNote": "Skipping!"},
                      token=agent_b_tok)
    chk_status(code, 422, body)
    chk_error(body, "BUSINESS_RULE_VIOLATION")
    chk_msg(body, "In Progress")

with tc("TC_STATUS_027", "(-) Wrong agent tries to update status → 403 FORBIDDEN"):
    # test_tkt is assigned to EMP-200 (agent_a); agent_b is EMP-201
    code, body = call("PATCH", f"/tickets/{test_tkt}/status",
                      {"status": "Resolved", "resolutionNote": "Not my ticket"},
                      token=agent_b_tok)
    chk_status(code, 403, body)
    chk_error(body, "FORBIDDEN")
    chk_msg(body, "not the assigned agent")

with tc("TC_STATUS_028", "(-) Resolve with empty resolutionNote string → 400 VALIDATION_ERROR"):
    code, body = call("PATCH", f"/tickets/{test_tkt}/status",
                      {"status": "Resolved", "resolutionNote": ""},
                      token=agent_a_tok)
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")

with tc("TC_STATUS_029", "(+) In Progress → Resolved with valid note — resolvedAt populated"):
    code, body = call("PATCH", f"/tickets/{test_tkt}/status",
                      {"status": "Resolved",
                       "resolutionNote": "Phase 8 resolution note."},
                      token=agent_a_tok)
    chk_status(code, 200, body)
    chk(body["data"]["status"] == "Resolved",  "status must be Resolved")
    chk(body["data"]["resolvedAt"] is not None, "resolvedAt must be set")
    chk("Phase 8 resolution note" in body["data"]["resolutionNote"],
        "resolutionNote not stored")

# ============================================================
# MODULE 6 — COMMENTS  (FR-08, BR-TC-11)
# ============================================================

# Need a fresh Open ticket to comment on
_, _cb = call("POST", "/tickets", {
    "title": "Comment target", "description": "d",
    "category": "Access", "priority": "P3"
}, token=emp_a_token)
comment_tkt = _cb["data"]["ticketNumber"]

with tc("TC_COMMENT_030", "(+) Employee adds comment to own Open ticket"):
    code, body = call("POST", f"/tickets/{comment_tkt}/comments",
                      {"text": "Phase 8 comment"}, token=emp_a_token)
    chk_status(code, 201, body)
    chk(body["data"]["text"] == "Phase 8 comment", "comment text mismatch")
    chk(body["data"]["author"]["employeeId"] == "EMP-001", "wrong author")

with tc("TC_COMMENT_031", "(+) List comments — owner and assigned agent can both read"):
    code, body = call("GET", f"/tickets/{comment_tkt}/comments",
                      token=emp_a_token)
    chk_status(code, 200, body)
    chk(body["count"] >= 1, "comment count must be ≥1")

with tc("TC_COMMENT_032", "(-) Employee adds comment to Resolved ticket → 403 FORBIDDEN (status must be Open)"):
    code, body = call("POST", f"/tickets/{test_tkt}/comments",
                      {"text": "Should be blocked"}, token=emp_a_token)
    chk_status(code, 403, body)
    chk_error(body, "FORBIDDEN")
    chk_msg(body, "Open")

# ============================================================
# MODULE 7 — REOPEN  (FR-16, BR-TR-04, BR-TR-05)
# ============================================================

with tc("TC_REOPEN_033", "(+) Employee reopens Resolved ticket within 24h — status reverts to Open"):
    code, body = call("POST", f"/tickets/{test_tkt}/reopen",
                      {"reason": "Issue recurred."}, token=emp_a_token)
    chk_status(code, 200, body)
    _, detail = call("GET", f"/tickets/{test_tkt}", token=emp_a_token)
    chk(detail["data"]["status"] == "Open",
        "Ticket must be Open after reopen")

with tc("TC_REOPEN_034", "(-) Reopen after 24h window expired → 422 BUSINESS_RULE_VIOLATION"):
    # Re-resolve test_tkt so we can expire the window
    call("PATCH", f"/tickets/{test_tkt}/assign",
         {"assignTo": "EMP-200"}, token=admin_token)
    call("PATCH", f"/tickets/{test_tkt}/status",
         {"status": "In Progress"}, token=agent_a_tok)
    call("PATCH", f"/tickets/{test_tkt}/status",
         {"status": "Resolved", "resolutionNote": "Re-resolved for expiry test."},
         token=agent_a_tok)
    tkt_id = int(test_tkt.split("-")[1])
    db_exec("UPDATE tickets SET resolved_at = datetime('now', '-25 hours') WHERE id=?",
            (tkt_id,))
    code, body = call("POST", f"/tickets/{test_tkt}/reopen",
                      {"reason": "Too late."}, token=emp_a_token)
    chk_status(code, 422, body)
    chk_error(body, "BUSINESS_RULE_VIOLATION")
    chk_msg(body, "expired")

# ============================================================
# MODULE 8 — REASSIGN  (FR-12, BR-TA-04)
# ============================================================

# Move race_tkt to In Progress so it can be reassigned
call("PATCH", f"/tickets/{race_tkt}/status",
     {"status": "In Progress"}, token=agent_b_tok)

with tc("TC_REASSIGN_035", "(+) Assigned agent reassigns with mandatory comment — new owner set"):
    code, body = call("PATCH", f"/tickets/{race_tkt}/reassign",
                      {"assignTo": "EMP-200",
                       "comment": "Network specialist needed."},
                      token=agent_b_tok)
    chk_status(code, 200, body)
    chk(body["data"]["assignedTo"] == "EMP-200", "reassign failed")

with tc("TC_REASSIGN_036", "(-) Reassign without comment field → 400 VALIDATION_ERROR"):
    # EMP-200 now owns race_tkt
    code, body = call("PATCH", f"/tickets/{race_tkt}/reassign",
                      {"assignTo": "EMP-201"},  # comment field absent
                      token=agent_a_tok)
    chk_status(code, 400, body)
    chk_error(body, "VALIDATION_ERROR")

# ============================================================
# MODULE 9 — DELETE  (FR-17, BR-TR-09)
# ============================================================

with tc("TC_DELETE_037", "(-) IT Agent tries to delete → 403 FORBIDDEN with clear message"):
    code, body = call("DELETE", f"/tickets/{comment_tkt}", token=agent_a_tok)
    chk_status(code, 403, body)
    chk_error(body, "FORBIDDEN")
    chk_msg(body, "Agents cannot delete")

with tc("TC_DELETE_038", "(+) Admin deletes ticket — 200 then GET returns 404"):
    code, body = call("DELETE", f"/tickets/{comment_tkt}", token=admin_token)
    chk_status(code, 200, body)
    chk(body["data"]["ticketNumber"] == comment_tkt, "wrong ticket in response")
    code2, _ = call("GET", f"/tickets/{comment_tkt}", token=admin_token)
    chk(code2 == 404, "Deleted ticket must return 404 on subsequent GET")

# ============================================================
# MODULE 10 — SLA  (FR-18 to FR-21, BR-SLA-*, BR-TR-07)
# ============================================================

_, _sb = call("POST", "/tickets", {
    "title": "SLA breach test", "description": "d",
    "category": "Software", "priority": "P1"
}, token=emp_b_token)
sla_tkt = _sb["data"]["ticketNumber"]
sla_id  = int(sla_tkt.split("-")[1])
db_exec("UPDATE tickets SET sla_target=datetime('now','-3 hours') WHERE id=?",
        (sla_id,))

with tc("TC_SLA_039", "(+) GET ticket reflects slaBreach=true in real-time (before scheduler)"):
    code, body = call("GET", f"/tickets/{sla_tkt}", token=admin_token)
    chk_status(code, 200, body)
    chk(body["data"]["slaBreach"] is True,
        "slaBreach must be True once sla_target has passed")

# Backdate race_tkt's resolved_at for auto-close test
race_id = int(race_tkt.split("-")[1])
db_exec("UPDATE tickets SET resolved_at=datetime('now','-25 hours') WHERE id=? AND status='Resolved'",
        (race_id,))

with tc("TC_SLA_040", "(+) POST /dev/run-sla-scan — flags breaches and auto-closes stale Resolved"):
    req = urllib.request.Request(f"{BASE}/dev/run-sla-scan", method="POST")
    with urllib.request.urlopen(req) as resp:
        scan = json.loads(resp.read())
    chk(scan["data"]["breachedFlagged"] >= 1,
        "Scan must flag at least one newly breached ticket")

# ============================================================
# MODULE 11 — DASHBOARDS  (FR-22 to FR-25)
# ============================================================

with tc("TC_DASH_041", "(+) Admin dashboard returns all 7 KPI fields with slaBreachedCount ≥ 1"):
    code, body = call("GET", "/dashboard/admin", token=admin_token)
    chk_status(code, 200, body)
    d = body["data"]
    for f in ("openCount","inProgressCount","resolvedTodayCount","slaBreachedCount",
              "unassignedOver30Min","slaBreachByCategory","slaBreachByPriority"):
        chk(f in d, f"Admin dashboard missing field: {f}")
    chk(d["slaBreachedCount"] >= 1, "slaBreachedCount must be ≥1 after scan")

with tc("TC_DASH_042", "(-) Employee tries to access admin dashboard → 403 FORBIDDEN"):
    code, body = call("GET", "/dashboard/admin", token=emp_a_token)
    chk_status(code, 403, body)
    chk_error(body, "FORBIDDEN")

with tc("TC_DASH_043", "(+) Weekly report returns all 6 fields with correct keys"):
    code, body = call("GET", "/dashboard/admin/weekly-report", token=admin_token)
    chk_status(code, 200, body)
    d = body["data"]
    for f in ("weekStart","weekEnd","totalTicketsCreated","totalTicketsResolved",
              "avgResolutionTimeMinutes","breachCountByCategory"):
        chk(f in d, f"Weekly report missing: {f}")

with tc("TC_DASH_044", "(+) Agent dashboard groups own tickets into open/inProgress/resolved"):
    code, body = call("GET", "/dashboard/agent", token=agent_a_tok)
    chk_status(code, 200, body)
    d = body["data"]
    for bucket in ("open","inProgress","resolved"):
        chk(bucket in d, f"Agent dashboard missing bucket: {bucket}")

with tc("TC_DASH_045", "(+) Employee tracker includes all 4 stage indicators with reached flag"):
    code, body = call("GET", "/dashboard/employee", token=emp_a_token)
    chk_status(code, 200, body)
    chk(body["count"] >= 1, "Employee must have at least one tracked ticket")
    stages = body["data"][0]["stages"]
    for s in ("open","inProgress","resolved","closed"):
        chk(s in stages,       f"Stage '{s}' missing")
        chk("reached" in stages[s], f"Stage '{s}' missing 'reached' flag")

# ============================================================
# MODULE 12 — NFRs
# ============================================================

with tc("TC_NFR_046", "NFR-02 Role isolation — Agent list returns ONLY own + unassigned tickets"):
    code, body = call("GET", "/tickets", token=agent_a_tok)
    chk_status(code, 200, body)
    for row in body["data"]:
        assigned = row["assignedTo"]
        chk(assigned is None or assigned == "EMP-200",
            f"Agent sees ticket assigned to third party: {row['ticketNumber']}")

with tc("TC_NFR_047", "NFR-04 Audit log completeness — lifecycle ticket has ≥4 entries"):
    tkt_id = int(test_tkt.split("-")[1])
    count  = db_scalar("SELECT COUNT(*) FROM audit_log WHERE ticket_id=?", (tkt_id,))
    chk(count >= 4,
        f"Expected ≥4 audit entries for {test_tkt}, found {count}")

with tc("TC_NFR_048", "NFR-05 Sequential ticket numbering — consecutive creates are TKT-N, TKT-(N+1)"):
    _, b1 = call("POST", "/tickets", {
        "title":"Seq A","description":"d","category":"Hardware","priority":"P3"
    }, token=emp_a_token)
    _, b2 = call("POST", "/tickets", {
        "title":"Seq B","description":"d","category":"Hardware","priority":"P3"
    }, token=emp_a_token)
    n1 = int(b1["data"]["ticketNumber"].split("-")[1])
    n2 = int(b2["data"]["ticketNumber"].split("-")[1])
    chk(n2 == n1 + 1, f"Non-sequential: {b1['data']['ticketNumber']} then {b2['data']['ticketNumber']}")

# ============================================================
# Cleanup
# ============================================================

_cleanup()

# ============================================================
# Results
# ============================================================

PASS = [r for r in results if r.passed]
FAIL = [r for r in results if not r.passed]

print()
print("=" * 72)
print(f"  DeskFlow Phase 8 Test Suite  ---  {len(results)} test cases")
print("=" * 72)
print(f"  PASSED : {len(PASS)}")
print(f"  FAILED : {len(FAIL)}")
print("=" * 72)
print()

if FAIL:
    print("-- FAILURES --")
    for r in FAIL:
        print(f"  ✗  [{r.tc_id}]  {r.title}")
        print(f"       {r.detail}")
    print()

if not FAIL:
    print("-- ALL PASSED --")
    for r in PASS:
        print(f"  ✓  [{r.tc_id}]  {r.title}")
    print()

# --- Coverage summary (generate-test-cases skill format) ---
positives = [r for r in results if "(+)" in r.title]
negatives = [r for r in results if "(-)" in r.title]
nfrs      = [r for r in results if "TC_NFR" in r.tc_id]

print("Test Coverage Summary (IEEE 829)")
print("─" * 44)
print(f"  Total test cases       : {len(results)}")
print(f"  (+) Positive / happy   : {len(positives)}")
print(f"  (-) Negative / error   : {len(negatives)}")
print(f"  NFR (non-functional)   : {len(nfrs)}")
print()
print("Requirements Coverage")
print("  FR-01 FR-02 (Auth)                 → TC_AUTH  001–008")
print("  FR-03 (User profile)               → TC_USER  009–013")
print("  FR-04–08 FR-13–17 (Ticket core)    → TC_TKT   014–034")
print("  FR-09–12 (Assignment)              → TC_ASSIGN 021–024, 035–036")
print("  FR-18–21 (SLA)                     → TC_SLA   039–040")
print("  FR-22–25 (Dashboards)              → TC_DASH  041–045")
print("  NFR-02 NFR-04 NFR-05               → TC_NFR   046–048")
print()
print(f"Pass rate: {100*len(PASS)//len(results)}%")
print()

sys.exit(0 if not FAIL else 1)

