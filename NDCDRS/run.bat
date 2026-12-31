@echo off
cd /d "%~dp0"
if not exist venv ( py -3 -m venv venv )
call venv\Scripts\activate
pip install -q -r requirements.txt
if not exist .env copy .env.example .env >nul
python manage.py migrate
python manage.py seed_raci
python manage.py seed_escalation_contacts
python manage.py seed_users
echo.
echo  NDCDRS is starting at  http://127.0.0.1:8000/
echo  (Ctrl+C to stop)
echo.
python manage.py runserver 127.0.0.1:8000
