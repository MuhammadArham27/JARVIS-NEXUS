@echo off
setlocal
cd /d "%~dp0"
echo ======================================================
echo  JARVIS STABLE EDITION v16 - WINDOWS INSTALLER RECIPE
echo ======================================================
echo This produces a setup-based source distribution, NOT a fully standalone
 echo executable. Python, Node.js and optional Ollama are required at install.
echo.
where iscc >nul 2>&1
if errorlevel 1 (
 echo Inno Setup 6 is required. Install it, then rerun this batch file.
 pause
 exit /b 1
)
if not exist "STABLE_INSTALLER.iss" exit /b 2
iscc STABLE_INSTALLER.iss
if errorlevel 1 (
 echo Installer build failed; inspect the Inno Setup log.
 pause
 exit /b 1
)
echo Installer recipe built. Test setup and prerequisites on a clean Windows VM.
pause
