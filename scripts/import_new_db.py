"""
Replace the database with database/smart_timetable_postgres.sql (muellim/fenn/qrup/ixtisas dataset).

  python scripts/import_new_db.py              # uses DATABASE_URL / POSTGRES_URL if set (PostgreSQL), else local SQLite
  python scripts/import_new_db.py --sqlite     # force local SQLite (instance/smart_timetable.db)

WARNING: the SQL file DROPs and recreates all data tables. Existing rooms are preserved and re-inserted.
Afterwards the app's safe migration (db.create_all + ALTER TABLE) and the default-password flagging
(must_change_password) are run automatically.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

if "--sqlite" in sys.argv:
    for var in ("DATABASE_URL", "POSTGRES_URL", "POSTGRES_URL_NON_POOLING", "NEON_DATABASE_URL"):
        os.environ.pop(var, None)

import app as A  # noqa: E402  (importing runs the safe startup init)
from sqlalchemy import text  # noqa: E402

TABLES = ["university", "faculty", "major", '"group"', '"user"', "course", "teacher_faculty",
          "teaching_assignment", "exam", "room", "enrollment", "schedule_entry"]

with A.app.app_context():
    mode = A.load_postgres_dump_into_db(force_reload=True)
    print(f"Imported into: {mode}  ({A.app.config['SQLALCHEMY_DATABASE_URI'].split('@')[-1]})")
    for t in TABLES:
        n = A.db.session.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
        print(f"  {t:22s} {n}")
    flagged = A.db.session.execute(text('SELECT COUNT(*) FROM "user" WHERE must_change_password')).scalar()
    print(f"  must_change_password=True: {flagged}")
