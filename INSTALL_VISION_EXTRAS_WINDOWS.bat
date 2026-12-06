@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Run SETUP_WINDOWS.bat first.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m pip install opencv-contrib-python mediapipe
if errorlevel 1 (
 echo Your Python version may not be supported by MediaPipe. Try Python 3.11 or 3.12.
) else (
 echo Vision extras installed. Face recognition and gesture controls may now work.
)
pause
