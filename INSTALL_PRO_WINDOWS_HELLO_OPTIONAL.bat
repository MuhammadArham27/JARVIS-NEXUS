@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat first.
 exit /b 1
)
echo Optional Windows Hello UserConsentVerifier WinRT adapter.
echo Requires Windows 10/11, configured Windows Hello and compatible Python.
echo This may require Windows-specific troubleshooting. No biometric templates are stored by JARVIS.
".venv\Scripts\python.exe" -m pip install winsdk
if errorlevel 1 (
 echo Windows Hello adapter setup failed. Use the local PRO passphrase fallback.
 exit /b 1
)
echo Adapter installed. Test a manual Hello prompt from PRO Operations Bridge.
