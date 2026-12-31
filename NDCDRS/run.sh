#!/usr/bin/env bash
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt
[ -f .env ] || cp .env.example .env
python manage.py migrate && python manage.py seed_raci && python manage.py seed_escalation_contacts && python manage.py seed_users
echo "NDCDRS is starting at http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000
