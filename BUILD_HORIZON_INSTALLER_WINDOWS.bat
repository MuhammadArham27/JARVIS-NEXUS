@echo off
setlocal
cd /d "%~dp0"
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
 echo Please install Inno Setup 6 from https://jrsoftware.org/isinfo.php
 echo This builder packages source code and the voice model. It does not bundle Python, Node, or Ollama.
 pause
 exit /b 1
)
"%ISCC%" HORIZON_INSTALLER.iss
if errorlevel 1 (
 echo Windows installer compilation failed. Check permissions and the Inno Setup compiler output.
 pause
 exit /b 1
)
echo Installer compiled in builds\.
echo IMPORTANT: Install and verify dependencies using SETUP_WINDOWS.bat on the destination PC.
pause
