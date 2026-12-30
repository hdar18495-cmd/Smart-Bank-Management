# SmartBank - Audit Report

## Audit scope
Reviewed the uploaded project archive at source level: Python syntax, dashboard module targets, import graph, configuration/secrets handling, and the supplied PostgreSQL schema. This is a static/source audit; live PostgreSQL operations and Tkinter screen workflows were not executed in this environment.

## Checks completed
- Parsed all 36 distributable Python source files: no syntax errors found.
- Verified all 11 module paths and class names configured in `DashboardWindow.MODULES`: all target files/classes exist.
- Imported the dashboard, login, and configured module packages in an isolated import check with dependency stubs: imports succeeded. This validates Python import structure only, not database behavior.
- Removed bundled `__pycache__` / `.pyc` files so stale compiled bytecode cannot shadow the current source.
- Removed duplicate legacy `database/dashboard/` implementation and old `*_backup.py` files from the release package.
- Removed the accidental scratch text file.
- Removed the real `.env` file from the release package and added `.env.example`.

## Changes made
1. Updated `login/login_window.py` dashboard transition:
   - invalidates import caches before importing the dashboard;
   - removes login widgets before building the dashboard on the same root window;
   - restores the login screen if dashboard construction fails;
   - routes the window close action through the dashboard cleanup method.
2. Added `.env.example` with placeholders only.
3. Updated `.gitignore` to exclude secrets, caches, and backup copies.

## Issues found that still need controlled implementation / live testing
1. **Credentials exposed in the uploaded archive:** the source ZIP contained a real `.env` file. The updated ZIP excludes it. Rotate/change the PostgreSQL password used by this project before continuing, then enter the new value in your local `.env`.
2. **Role permissions are not enforced by the dashboard:** the user/role module manages `role_permissions`, but the dashboard does not check permissions before showing/opening modules. Login currently selects the `Admin` role only. This needs a deliberate role-access design and tests before changing access behavior.
3. **Login attempt protection is incomplete:** `failed_login_attempts` is incremented, but no lockout threshold or lockout duration is implemented.
4. **Audit logging is not implemented in application code:** `audit_logs` exists in the SQL schema, but no application code writes to it.
5. **Database backup/restore is not implemented:** no `pg_dump` / `pg_restore` workflow or backup UI/script was found.
6. **Database schema migrations were not run:** the archive contains `database/schema.sql`, but this audit did not connect to or modify the user's live database. Existing databases may differ from the schema file.
7. **End-to-end tests remain:** module CRUD, money transfer atomicity, cheque/card operations, reports, logout/close behavior, and backup restore must be tested against a copy of the actual database.

## Important limitation
No live database connection was made and no user data/schema was modified. The project should not be described as production-ready or security-certified based on this static audit alone.
\n\n## Security Step 1 — Login lockout\n- Added a five-failed-attempt temporary lockout (15 minutes).\n- Added `locked_until` migration: `database/migrations/001_add_login_lockout.sql`.\n- Existing installations must run the migration once before launching this version.\n\n\n## Security Step 2 — Login audit events\n- Added best-effort audit writer in `database/audit.py`.\n- Login success, invalid password, unknown username, inactive account, and active lockout events are recorded.\n- Passwords are never written to audit details.\n- Existing installations should run `database/migrations/002_create_audit_logs.sql` once.\n