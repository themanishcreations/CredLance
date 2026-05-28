@echo off
cd /d "%~dp0..\backend"
echo Starting Credlance API on http://localhost:8000
echo.
"%~dp0..\backend\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
