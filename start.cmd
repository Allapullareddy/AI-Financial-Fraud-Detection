@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto fail
".venv\Scripts\python.exe" -c "import streamlit,sklearn,mysql.connector,plotly" || goto fail
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
pause
exit /b
:fail
echo Missing environment or libraries. Run setup.cmd first.
pause
exit /b 1
