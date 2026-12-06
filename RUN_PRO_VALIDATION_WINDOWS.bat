@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat first.
 exit /b 1
)
echo ===== JARVIS PRO v18 local security tests =====
".venv\Scripts\python.exe" tools\pro_validation.py
if errorlevel 1 exit /b 1
echo ===== Earlier JARVIS v17 regression tests =====
".venv\Scripts\python.exe" tools\complete_validation.py
if errorlevel 1 exit /b 1
echo ===== Device checks (explicit flags and consent ONLY) =====
echo To test hardware separately, run:
echo .venv\Scripts\python.exe tools\windows_hardware_selftest.py --mic --camera --ollama
exit /b 0
