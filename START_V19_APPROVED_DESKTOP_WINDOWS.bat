@echo off
setlocal
cd /d "%~dp0"
echo WARNING: This session permits reviewed local keyboard/mouse actions after login.
echo Press Ctrl+C to cancel, or any key to continue after closing sensitive windows.
pause >nul
set "JARVIS_PRO_STRICT_AUTH=1"
set "JARVIS_ALLOW_DESKTOP_ACTIONS=1"
call START_JARVIS.bat
