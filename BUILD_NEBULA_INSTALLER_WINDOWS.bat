@echo off
setlocal
cd /d "%~dp0"
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
 echo Install Inno Setup 6 from https://jrsoftware.org/isinfo.php
 echo This is a source-package installer, NOT an offline all-in-one runtime.
 pause
 exit /b 1
)
"%ISCC%" NEBULA_INSTALLER.iss
if errorlevel 1 (
 echo NEBULA installer build failed.
 pause
 exit /b 1
)
echo Source installer ready inside builds. Verify on Windows before distributing.
pause
