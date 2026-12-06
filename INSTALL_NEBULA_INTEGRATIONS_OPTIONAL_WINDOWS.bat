@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_WINDOWS.bat first.
  pause
  exit /b 1
)
echo Optional NEBULA browser, Windows UIA and localhost MQTT integrations.
echo No remote control or webcam is enabled by this installer.
".venv\Scripts\python.exe" -m pip install "playwright>=1.51,<2" "pywinauto>=0.6.9,<1" "paho-mqtt>=2,<3"
if errorlevel 1 (
  echo Optional dependency installation failed.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m playwright install chromium
if errorlevel 1 echo Chromium installation failed. Browser inspection will remain unavailable.
echo.
echo Optional components installed. Test locally and review privacy permissions.
pause
