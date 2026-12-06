@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Missing Python environment. Run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
if not exist "desktop\node_modules" (
  echo Missing Electron environment. Run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
echo Starting JARVIS STABLE v16 with backend watchdog.
echo Only the local Python backend is automatically restarted; no unfinished actions are replayed.
start "JARVIS Supervised Backend" cmd /k "call .venv\Scripts\activate.bat && python tools\stable_backend_supervisor.py"
start "JARVIS Vite UI" cmd /k "cd /d desktop && npm run dev"
timeout /t 6 /nobreak >nul
start "JARVIS Electron Desktop" cmd /k "cd /d desktop && npm run electron"
echo Launch complete. All integrations remain permission controlled.
pause
