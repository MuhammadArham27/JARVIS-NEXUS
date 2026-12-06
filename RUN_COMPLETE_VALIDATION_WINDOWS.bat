@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat first.
 exit /b 1
)
echo Running JARVIS COMPLETE v17 offline tests. No microphone or camera started.
".venv\Scripts\python.exe" tools\complete_validation.py
if errorlevel 1 (echo COMPLETE validation failed.&exit /b 1)
".venv\Scripts\python.exe" -m py_compile backend\nexus_complete.py backend\nexus_complete_routes.py
if errorlevel 1 exit /b 1
where node >nul 2>&1
if errorlevel 1 (echo Node not available: skip JavaScript syntax check.&exit /b 1)
node --check desktop\complete-ui.js
if errorlevel 1 exit /b 1
echo Core v17 offline tests passed. Hardware tests remain separate.
