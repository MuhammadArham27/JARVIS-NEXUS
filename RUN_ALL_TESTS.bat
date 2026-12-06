@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat and SETUP_TESTS.bat first.
 exit /b 1
)
".venv\Scripts\python.exe" -m jarvis.selftest
exit /b %ERRORLEVEL%
