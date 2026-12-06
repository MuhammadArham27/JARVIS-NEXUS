@echo off
setlocal
cd /d "%~dp0"
echo JARVIS TEST-READY v19: strict local authorization enabled.
set "JARVIS_PRO_STRICT_AUTH=1"
set "JARVIS_ALLOW_DESKTOP_ACTIONS=0"
call START_JARVIS.bat
