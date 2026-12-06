@echo off
setlocal
cd /d "%~dp0"
echo JARVIS PRO v18 - source installer build
where iscc >nul 2>&1
if errorlevel 1 (
  echo Inno Setup 6 is not installed. Install it on Windows before building.
  exit /b 1
)
if not exist "PRO_INSTALLER.iss" exit /b 2
iscc PRO_INSTALLER.iss
if errorlevel 1 exit /b 3
echo Source installer generated in dist-installer.
echo It is NOT a self-contained executable; Python, Node and optional Ollama are separate.
