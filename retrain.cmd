@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto fail
if not exist data\creditcard.csv (
".venv\Scripts\python.exe" download.py || goto fail
)
".venv\Scripts\python.exe" train_model.py || goto fail
echo Finished. See reports and restart the dashboard.
pause
exit /b 0
:fail
echo Check setup, dataset and logs above.
pause
exit /b 1
