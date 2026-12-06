; Built on Windows ONLY after BUILD_V19_WINDOWS.ps1 completes successfully.
; Bundles packaged Electron frontend, Python backend and local Vosk model.
#define AppName "J.A.R.V.I.S. NEXUS TEST-READY"
#define AppVersion "19.0"
[Setup]
AppId={{A8B2E6DC-330C-4568-8131-BC3E14A1D91D}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\JARVIS-NEXUS
DefaultGroupName=JARVIS NEXUS
OutputDir=installer-output
OutputBaseFilename=JARVIS-NEXUS-v19-Windows-Setup
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
PrivilegesRequired=lowest
WizardStyle=modern
UninstallDisplayIcon={app}\JarvisNexus.exe
SetupIconFile=desktop\jarvis-icon.ico
[Files]
Source: "desktop\build-electron\win-unpacked\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "*.db,*.sqlite,*.sqlite3,.env"
[Icons]
Name: "{autoprograms}\JARVIS NEXUS v19"; Filename: "{app}\JarvisNexus.exe"
Name: "{autodesktop}\JARVIS NEXUS v19"; Filename: "{app}\JarvisNexus.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Create desktop shortcut"; GroupDescription: "Additional shortcuts:"
[Run]
Filename: "{app}\JarvisNexus.exe"; Description: "Launch JARVIS NEXUS"; Flags: postinstall nowait skipifsilent unchecked
