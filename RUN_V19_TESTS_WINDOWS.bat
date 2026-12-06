@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_WINDOWS.bat before the automated tests.
  exit /b 1
)
echo ===== JARVIS v19 integration and security tests =====
.venv\Scripts\python.exe tests\test_v19_integrations.py
if errorlevel 1 exit /b 1
echo ===== JARVIS PRO v18 regression =====
.venv\Scripts\python.exe tools\pro_validation.py
if errorlevel 1 exit /b 1
echo ===== JARVIS COMPLETE v17 regression =====
.venv\Scripts\python.exe tools\complete_validation.py
if errorlevel 1 exit /b 1
echo ===== STABLE v16 regression =====
.venv\Scripts\python.exe tools\stable_validation.py
if errorlevel 1 exit /b 1
echo ===== FULL BACKEND IMPORT AND ROUTE CHECKS =====
.venv\Scripts\python.exe tools\v19_live_backend_smoke.py
if errorlevel 1 exit /b 1
echo.
echo ALL AUTOMATED SOFTWARE CHECKS PASSED ON THIS PC.
echo Next: RUN_V19_HARDWARE_WINDOWS.bat for real microphone/camera/Hello testing.
echo If you want a standalone .exe installer, build using BUILD_V19_WINDOWS.ps1.
exit /b 0
