@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if not exist ".venv\Scripts\python.exe" goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
if not exist .env copy .env.example .env
echo Ready. Double-click start.cmd
pause
exit /b 0
:fail
echo Setup failed. Check Python 3.12, internet access and errors above.
pause
exit /b 1
