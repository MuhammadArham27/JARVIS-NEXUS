@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
echo ECLIPSE optional read-only Windows accessibility window inspection.
echo This installs pywinauto inside the local JARVIS virtual environment.
echo No accessibility inspection starts automatically.
".venv\Scripts\python.exe" -m pip install "pywinauto>=0.6.8,<1"
if errorlevel 1 (
  echo Installation failed.
  pause
  exit /b 1
)
echo Installed. Open ECLIPSE Desktop Intelligence and give explicit approval.
pause
