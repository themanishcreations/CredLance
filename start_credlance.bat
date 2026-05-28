@echo off
setlocal enabledelayedexpansion

title Credlance Starter
cd /d "%~dp0"

echo.
echo ==========================================
echo  Credlance one-click local starter
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found on PATH.
  echo Install Python 3.12+ and try again.
  pause
  exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] npm was not found on PATH.
  echo Install Node.js 22+ and try again.
  pause
  exit /b 1
)

if not exist ".env" (
  echo [SETUP] Creating .env from .env.example
  copy ".env.example" ".env" >nul
)

if not exist "backend\.venv\Scripts\python.exe" (
  echo [SETUP] Creating backend virtual environment
  python -m venv "backend\.venv"
  if errorlevel 1 (
    echo [ERROR] Failed to create backend virtual environment.
    pause
    exit /b 1
  )
)

echo [SETUP] Installing backend dependencies if needed
"backend\.venv\Scripts\python.exe" -m pip install --upgrade pip
"backend\.venv\Scripts\python.exe" -m pip install -r "backend\requirements.txt"
if errorlevel 1 (
  echo [ERROR] Backend dependency install failed.
  pause
  exit /b 1
)

if not exist "node_modules\next" (
  echo [SETUP] Installing frontend dependencies
  call npm install --no-audit --no-fund --legacy-peer-deps
  if errorlevel 1 (
    echo [ERROR] Frontend dependency install failed.
    pause
    exit /b 1
  )
)

echo.
echo [START] Opening Credlance API on http://localhost:8000
start "Credlance API" cmd /k call "%~dp0scripts\run_backend.bat"

echo [START] Opening Credlance frontend on http://localhost:3000
start "Credlance Frontend" cmd /k call "%~dp0scripts\run_frontend.bat"

echo.
echo Credlance is starting.
echo Backend:  http://localhost:8000/api/v1/health
echo Frontend: http://localhost:3000
echo.
echo Keep the two server windows open while developing.
pause
