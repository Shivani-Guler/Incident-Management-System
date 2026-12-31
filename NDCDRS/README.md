# NDCDRS — one folder, one command

Frontend (`frontend/index.html`) and backend (Django + DRF) run together on ONE server.

## Run (Windows)
Double-click `run.bat`  (or run it in PowerShell), then open  http://127.0.0.1:8000/

It creates the virtual env, installs packages, creates `.env`, migrates the DB,
loads the RACI matrix + demo logins, and starts the server.

## Run (Mac/Linux)
`./run.sh`

## Logins (created by seed_users)
admin@ndcdrs.gov.in / admin123 · director@ndcdrs.gov.in / director123
shift.incharge@ndcdrs.gov.in / shift123 · user@ndcdrs.gov.in / user123
Change these passwords before real use (Admin > Manage Employees, or /admin/).

## Django admin (edit RACI contacts, add emails)
http://127.0.0.1:8000/admin/  — create a login first:  python manage.py createsuperuser

## Use PostgreSQL instead of SQLite
Create an empty database `ndcdrs`, then edit `.env`:
DB_ENGINE=postgres, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT — then run `run.bat` again.

## Emails
DEMO_MODE=True in `.env` logs notifications only. Add real emails to RACI contacts in /admin/,
fill the EMAIL_* settings, set DEMO_MODE=False to actually send.

For today's demo, `.env` has `DEMO_EMAIL_OVERRIDE=sushmatondihals@gmail.com` set, so every
incident-raised email is sent for real to that one inbox regardless of DEMO_MODE or whether
the actual RACI contact has an email on file yet. Before this will really send, put a Gmail
App Password in `EMAIL_HOST_PASSWORD` in `.env` (instructions are in the file itself). Remove
`DEMO_EMAIL_OVERRIDE` once every RACI/officer contact has a real email entered in /admin/.

## Escalation contacts (vendor/OEM + officers)
Seeded from `escalation_matrix.pdf` via `python manage.py seed_escalation_contacts` — covers
Trellix, FortiNet, F5, Railtel, PGCIL, HPE, HPI, Numeric UPS, Vertiv, SIPL, Rittal, CPWD,
NDC-DRS-BLR Officers and DCO Karnataka. Editable in /admin/ under "Escalation contacts", or
via `GET /api/raci/escalation-contacts/?category=Trellix`. Note: the PDF gives phone numbers
for the internal officer contacts but no email addresses — that's why the demo email override
above exists.

## Tests
python manage.py test
