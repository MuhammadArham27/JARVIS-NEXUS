@echo off
setlocal
cd /d "%~dp0"
echo PRO Strict Authentication: local login required for legacy mutating API calls.
echo Some old scripts and integrations will be refused until you unlock PRO Operations Bridge.
echo This is opt-in, not Windows Hello or OS sandboxing.
set "JARVIS_PRO_STRICT_AUTH=1"
call START_JARVIS.bat
