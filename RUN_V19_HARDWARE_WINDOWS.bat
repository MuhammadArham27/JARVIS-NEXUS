@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_WINDOWS.bat first.
  exit /b 1
)
echo ===== EXPLICIT HARDWARE VALIDATION =====
echo This test will activate your microphone for 3 seconds,
echo read one camera frame, request Windows Hello consent,
echo and inspect desktop dimensions and the local Ollama server.
echo No audio or camera frames are saved.
choice /c YN /m "Approve these specific local hardware tests"
if errorlevel 2 exit /b 1
.venv\Scripts\python.exe tools\windows_hardware_validation.py --microphone --camera --hello --desktop --ollama --yes
if errorlevel 1 (
 echo At least one hardware test failed or was unavailable. See the printed report in data\validation.
 exit /b 1
)
echo ALL REQUESTED HARDWARE TESTS PASSED ON THIS PC.
exit /b 0
