@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_WINDOWS.bat first.
  exit /b 1
)
echo Installing OPTIONAL speaker analysis libraries into local virtual environment...
echo This is not required for normal JARVIS chat or voice recognition.
call .venv\Scripts\python.exe -m pip install numpy scipy resemblyzer
if errorlevel 1 (
 echo Speaker similarity dependencies failed. See COMPLETION_INTEGRATIONS.md
 exit /b 1
)
echo For local speaker diarization, consult the model-specific installation instructions.
echo pyannote.audio and its large pretrained pipeline are NOT auto-downloaded here.
echo Speaker similarity must never be used to authorize desktop commands.
