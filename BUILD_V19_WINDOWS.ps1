# Run on Windows PowerShell from the extracted JARVIS project root.
# Builds a PyInstaller backend, Vite static UI, packaged Electron, then Inno Setup installer.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not $IsWindows -and $env:OS -ne 'Windows_NT') { throw 'Build must run on Windows.' }
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { throw 'Run SETUP_WINDOWS.bat first.' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw 'Install Node.js 20+ and npm.' }
$inno = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $inno)) { throw 'Install Inno Setup 6 before building.' }
# Never include data/, passphrase files or credentials in the installer.
& $py -m pip install 'pyinstaller>=6,<7'
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller installation failed.' }
Push-Location desktop
try {
  npm install --no-audit --no-fund
  if ($LASTEXITCODE -ne 0) { throw 'npm install failed.' }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw 'Vite build failed.' }
} finally { Pop-Location }
& $py -m PyInstaller --noconfirm --clean --distpath dist-py --workpath build-py JarvisBackend.spec
if ($LASTEXITCODE -ne 0) { throw 'Python backend packaging failed.' }
if (-not (Test-Path 'dist-py\JarvisBackend\JarvisBackend.exe')) { throw 'Backend executable not produced.' }
Push-Location desktop
try {
  npm run pack:windows
  if ($LASTEXITCODE -ne 0) { throw 'Electron packaging failed.' }
} finally { Pop-Location }
if (-not (Test-Path 'desktop\build-electron\win-unpacked\JarvisNexus.exe')) { throw 'Electron executable missing.' }
& $inno 'V19_STANDALONE_INSTALLER.iss'
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup installer build failed.' }
Write-Host 'Installer created in installer-output\. Test it on a clean Windows account before distributing.'
