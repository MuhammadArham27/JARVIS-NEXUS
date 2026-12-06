@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
if not exist "desktop\node_modules" (
  echo Please run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
echo Starting J.A.R.V.I.S. NEXUS TEST-READY EDITION v19.0...
start "JARVIS Python Backend" cmd /k "call .venv\Scripts\activate.bat && python -m uvicorn backend.main:app --host 127.0.0.1 --port 8010"
start "JARVIS Vite UI" cmd /k "cd /d desktop && npm run dev"
timeout /t 5 /nobreak >nul
start "JARVIS Desktop" cmd /k "cd /d desktop && npm run electron"
echo.
echo Three processes have been started. Keep the backend and Vite windows open.
echo For local AI, Ollama must also be running.
echo.
