"""DeskFlow demo data seeder — clean, minimal, story-driven.

Wipes all tickets / comments / audit_log, then inserts 8 carefully
chosen tickets that cover every status, every priority, SLA breach,
unassigned alert, and each role view — without burying the demo in noise.

Run from the backend/ directory:
    python seed_mock_data.py          # wipes + reseeds
    python seed_mock_data.py check    # just print current counts
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import db
from app.repositories import audit_repo, comment_repo, ticket_repo, user_repo


def _now(delta: timedelta = timedelta()) -> str:
    return (datetime.now(timezone.utc) + delta).strftime("%Y-%m-%d %H:%M:%S")


def _ensure_user(conn, emp_id, name, email, mobile, role):
    if not user_repo.find_by_employee_id(conn, emp_id):
        user_repo.insert(conn, emp_id, name, email, mobile, role)
        print(f"  + user {emp_id}  {name}  ({role})")


def _insert_ticket(conn, *, raised_by, assigned_to, title, description,
                   category, priority, status, notes=None,
                   resolution_note=None, created_delta, sla_target_delta,
                   sla_breached=False, resolved_delta=None, closed_delta=None):
    created_at  = _now(created_delta)
    sla_target  = _now(sla_target_delta)
    resolved_at = _now(resolved_delta) if resolved_delta else None
    closed_at   = _now(closed_delta)   if closed_delta   else None

    cur = conn.execute(
        """
        INSERT INTO tickets (
            raised_by, assigned_to, title, description, category, priority,
            status, notes, resolution_note, sla_target, sla_breached,
            created_at, updated_at, resolved_at, closed_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (raised_by, assigned_to, title, description, category, priority,
         status, notes, resolution_note, sla_target,
         1 if sla_breached else 0,
         created_at, created_at, resolved_at, closed_at),
    )
    return int(cur.lastrowid)


def _audit_lifecycle(conn, ticket_id, raised_by, assigned_to, status):
    """Write the minimum audit trail matching the ticket current state."""
    audit_repo.insert(conn, ticket_id=ticket_id, actor_id=raised_by,
                      action="CREATE", from_value=None, to_value="Open")
    if assigned_to:
        audit_repo.insert(conn, ticket_id=ticket_id, actor_id="EMP-100",
                          action="ASSIGN", from_value=None, to_value=assigned_to)
    if status in ("In Progress", "Resolved", "Closed"):
        audit_repo.insert(conn, ticket_id=ticket_id, actor_id=assigned_to or "EMP-100",
                          action="STATUS_CHANGE", from_value="Open", to_value="In Progress")
    if status in ("Resolved", "Closed"):
        audit_repo.insert(conn, ticket_id=ticket_id, actor_id=assigned_to or "EMP-100",
                          action="STATUS_CHANGE", from_value="In Progress", to_value="Resolved")
    if status == "Closed":
        audit_repo.insert(conn, ticket_id=ticket_id, actor_id=raised_by,
                          action="STATUS_CHANGE", from_value="Resolved", to_value="Closed")


# -----------------------------------------------------------------------
# 8 DEMO TICKETS - one clear story each
# -----------------------------------------------------------------------
# TKT-1  VPN not connecting         EMP-001  unassigned  Open   P1  2h old  unassigned alert
# TKT-2  Laptop battery drains      EMP-001  EMP-200     Open   P3  normal  assigned open
# TKT-3  Outlook crashes            EMP-002  EMP-201     InProg P1  SLA BREACHED (red badge)
# TKT-4  Floor 3 printer offline    EMP-002  EMP-200     InProg P2  normal in-progress
# TKT-5  Salesforce access request  EMP-001  EMP-201     Resolv P2  30min ago - reopen window open
# TKT-6  Slack iOS notifications    EMP-002  EMP-202     Resolv P3  26h ago  - past window, auto-closeable
# TKT-7  GitHub Enterprise access   EMP-001  unassigned  Open   P3  very recent
# TKT-8  External monitor flickers  EMP-002  EMP-200     Closed P2  2 days ago
# -----------------------------------------------------------------------

TICKETS = [
    dict(
        raised_by="EMP-001", assigned_to=None, status="Open",
        title="VPN not connecting from home network",
        description="VPN client throws error 0x80004005 every morning. Entire WFH team affected.",
        category="Network", priority="P1",
        notes="Reproduced on Wi-Fi and wired. Started after the latest VPN client update.",
        created_delta=timedelta(hours=-2),
        sla_target_delta=timedelta(minutes=30),     # SLA tight but not breached yet
    ),
    dict(
        raised_by="EMP-001", assigned_to="EMP-200", status="Open",
        title="Laptop battery drains in under an hour",
        description="Dell Latitude 5520 drops from 100 to 0 percent in about 45 minutes.",
        category="Hardware", priority="P3",
        notes="BIOS 1.18.0. Issue appeared after the latest Windows monthly patch.",
        created_delta=timedelta(hours=-3),
        sla_target_delta=timedelta(hours=5),
    ),
    dict(
        raised_by="EMP-002", assigned_to="EMP-201", status="In Progress",
        title="Outlook 365 crashes on startup",
        description="Crash occurs at the loading splash screen. Safe-mode also fails.",
        category="Software", priority="P1",
        sla_breached=True,
        created_delta=timedelta(hours=-5),
        sla_target_delta=timedelta(hours=-3),       # SLA target passed 3h ago
    ),
    dict(
        raised_by="EMP-002", assigned_to="EMP-200", status="In Progress",
        title="Floor 3 shared printer offline",
        description="HP LaserJet M404n shows green light but no jobs print. Restart did not help.",
        category="Hardware", priority="P2",
        created_delta=timedelta(hours=-1),
        sla_target_delta=timedelta(hours=3),
    ),
    dict(
        raised_by="EMP-001", assigned_to="EMP-201", status="Resolved",
        title="Salesforce access for new joiner",
        description="New employee EMP-005 needs Salesforce read/write access provisioned.",
        category="Access", priority="P2",
        resolution_note="Provisioned via SCIM connector. Login and data access verified.",
        created_delta=timedelta(hours=-4),
        sla_target_delta=timedelta(hours=0),
        resolved_delta=timedelta(minutes=-30),      # 30 min ago - inside 24h reopen window
    ),
    dict(
        raised_by="EMP-002", assigned_to="EMP-202", status="Resolved",
        title="Slack push notifications missing on iOS",
        description="Slack desktop pings fine but the iPhone app is completely silent.",
        category="Software", priority="P3",
        resolution_note="Reinstalled Slack and re-added the workspace. Notifications restored.",
        created_delta=timedelta(hours=-30),
        sla_target_delta=timedelta(hours=-22),
        resolved_delta=timedelta(hours=-26),        # 26h ago - past 24h reopen window, auto-closeable
    ),
    dict(
        raised_by="EMP-001", assigned_to=None, status="Open",
        title="GitHub Enterprise account for Project Alpha",
        description="Need write access to the alpha-mobile repo. Project kick-off is Monday.",
        category="Access", priority="P3",
        created_delta=timedelta(minutes=-15),       # very recent - below 30-min unassigned threshold
        sla_target_delta=timedelta(hours=8),
    ),
    dict(
        raised_by="EMP-002", assigned_to="EMP-200", status="Closed",
        title="External monitor flickers on HDMI dock",
        description="Dell U2719D flickers after display sleep or wake cycle. Only on the WD19TB dock.",
        category="Hardware", priority="P2",
        resolution_note="Replaced the HDMI cable. Flicker completely resolved.",
        created_delta=timedelta(days=-2),
        sla_target_delta=timedelta(days=-1, hours=20),
        resolved_delta=timedelta(days=-2, hours=3),
        closed_delta=timedelta(hours=-1),
    ),
]


def seed(conn):
    # Third agent - needed for reassign dropdown and TKT-6
    _ensure_user(conn, "EMP-202", "Rohit Iyer",
                 "rohit.iyer@techcorp.com", "9000000202", "IT Agent")

    for t in TICKETS:
        ticket_id = _insert_ticket(conn, **t)
        _audit_lifecycle(conn, ticket_id,
                         t["raised_by"], t.get("assigned_to"), t["status"])
        print(f"  + TKT-{ticket_id:04d}  [{t['status']:<11}]  {t['title']}")

    # Two comments on the first two Open tickets (BR-TC-11 satisfied for demo)
    tkt1 = conn.execute("SELECT id FROM tickets WHERE title LIKE 'VPN not%'").fetchone()[0]
    tkt2 = conn.execute("SELECT id FROM tickets WHERE title LIKE 'Laptop battery%'").fetchone()[0]
    comment_repo.insert(conn, tkt1, "EMP-001",
                        "Also tried reinstalling the VPN client - same error every time.")
    comment_repo.insert(conn, tkt2, "EMP-001",
                        "Started three days ago right after the Windows monthly update.")
    print("  + 2 comments on TKT-0001 and TKT-0002")

    conn.commit()
    print("\nDemo data seeded.")
    _print_summary(conn)


def _print_summary(conn):
    rows = conn.execute(
        "SELECT status, COUNT(*) FROM tickets GROUP BY status"
    ).fetchall()
    total    = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    breached = conn.execute("SELECT COUNT(*) FROM tickets WHERE sla_breached=1").fetchone()[0]
    comments = conn.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
    audits   = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
    print()
    print("  Tickets by status:")
    for status, cnt in sorted(rows, key=lambda r: r[0]):
        print(f"    {status:<14} {cnt}")
    print(f"  SLA breached   : {breached}")
    print(f"  Comments       : {comments}")
    print(f"  Audit entries  : {audits}")
    print(f"  Total tickets  : {total}")


def reset_and_seed():
    conn = db.get_connection()
    try:
        print("Resetting tickets, comments, audit_log ...")
        conn.execute("DELETE FROM comments")
        conn.execute("DELETE FROM audit_log")
        conn.execute("DELETE FROM tickets")
        conn.execute(
            "DELETE FROM sqlite_sequence WHERE name IN "
            "('tickets','comments','audit_log')"
        )
        conn.commit()
        print("Seeding 8 demo tickets ...")
        seed(conn)
    finally:
        conn.close()


def check():
    conn = db.get_connection()
    try:
        _print_summary(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    arg = (sys.argv[1].lower() if len(sys.argv) > 1 else "").strip()
    if arg == "check":
        check()
    else:
        reset_and_seed()
