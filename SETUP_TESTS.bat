@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat first.
 exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements-test.txt
if errorlevel 1 exit /b 1
pushd desktop
call npm install
if errorlevel 1 (popd & exit /b 1)
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.qa-browser"
call npx playwright install chromium
if errorlevel 1 (popd & exit /b 1)
popd
echo Test dependencies installed. No tests or hardware checks were run.
