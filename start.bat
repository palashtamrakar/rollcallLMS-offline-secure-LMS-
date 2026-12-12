@echo off
cd /d "%~dp0"
echo Starting Roll Call LMS. Connect the pendriveData drive if prompted.
if exist "backend\.venv\Scripts\python.exe" (
    "backend\.venv\Scripts\python.exe" backend\storage_bootstrap.py
    exit /b
)
if exist "%LocalAppData%\Programs\Python\Python313\python.exe" (
    "%LocalAppData%\Programs\Python\Python313\python.exe" backend\storage_bootstrap.py
    exit /b
)
where py >nul 2>nul
if not errorlevel 1 (
    py -3 backend\storage_bootstrap.py
    exit /b
)

echo Python was not found. Install Python 3.11 or newer, or create backend\.venv as described in SETUP_GUIDE.md.
exit /b 1
