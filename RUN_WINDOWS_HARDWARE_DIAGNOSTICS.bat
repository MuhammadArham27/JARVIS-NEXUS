@echo off
setlocal
cd /d "%~dp0"
echo JARVIS: hardware checks are OFF unless requested with command-line flags.
python tools\windows_hardware_selftest.py %*
if errorlevel 1 echo Diagnostics reported a failure.
pause
