@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
echo Running JARVIS STABLE offline automated tests...
python tools\stable_validation.py
set RC=%errorlevel%
echo.
echo For real microphone, camera, Ollama and Windows device tests run:
echo   RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat
pause
exit /b %RC%
