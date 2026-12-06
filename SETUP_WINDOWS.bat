@echo off
setlocal
cd /d "%~dp0"
echo.
echo =====================================================
echo   J.A.R.V.I.S. NEXUS TEST-READY v19.0 - WINDOWS SETUP
echo =====================================================
echo.
where py >nul 2>&1
if %errorlevel% equ 0 (
  py -3.12 -m venv .venv 2>nul
  if errorlevel 1 py -3.11 -m venv .venv 2>nul
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo Python 3.11 or 3.12 is required. Install it and retry.
    echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
    exit /b 1
  )
  python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo Could not create Python 3.11 or 3.12 environment.
  echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Python package installation failed. Check your network connection.
  echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
  exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
  echo Node.js LTS with npm is required. Install it and rerun this setup.
  echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
  exit /b 1
)
pushd desktop
call npm install
if errorlevel 1 (
  echo Desktop dependency installation failed.
  popd
  echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
  exit /b 1
)
popd
if not exist "jarvis.env" copy "jarvis.env.example" "jarvis.env" >nul
echo.
echo Setup complete. For LOCAL AI: install Ollama, then run:
echo   ollama pull qwen2.5:3b
echo   ollama serve
echo.
echo Then launch START_JARVIS.bat
 echo For face/gesture recognition, also run INSTALL_VISION_EXTRAS_WINDOWS.bat
echo For browser automation/UIA/MQTT, optionally run INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat
pause
