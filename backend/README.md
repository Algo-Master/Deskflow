# DeskFlow Backend

FastAPI REST API + SQLite. Phase 1 sets up the database layer only —
routes/services land in later phases (see [../PLAN.md](../PLAN.md)).

## Run

```powershell
# 1. (Recommended) create + activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies (4 pure-Python packages)
pip install -r requirements.txt

# 3. Start the API (main.py lands in Phase 2)
uvicorn app.main:app --reload --port 3000
```

The SQLite database is auto-created at `../database/deskflow.db` on the
first call to `app.db.get_connection()`, and seeded with five demo users
from `../database/seed.sql`. Delete the `.db` file to reset.

## Layout

```
app/
├── db.py          # SQLite connection helper (Phase 1)
├── routes/        # FastAPI routers          (Phase 2+)
├── services/      # Business rules           (Phase 2+)
└── repositories/  # SQL data access          (Phase 2+)
```
