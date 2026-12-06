@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP_WINDOWS.bat first.
 pause
 exit /b 1
)
call ".venv\Scripts\activate.bat"
echo Installing OPTIONAL serial and loopback MQTT bridge dependencies.
python -m pip install "pyserial>=3.5,<4" "paho-mqtt>=2,<3"
if errorlevel 1 echo Optional hardware installation failed; main TITAN remains available.
pause
