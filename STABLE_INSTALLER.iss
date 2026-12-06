; JARVIS NEXUS STABLE v16 source/dependency installation recipe.
; This package is NOT a standalone binary. Windows must provide Python 3.11/3.12,
; Node.js LTS, and optional Ollama. The user runs SETUP_WINDOWS.bat after installation.
#define MyAppName "J.A.R.V.I.S. NEXUS STABLE"
#define MyAppVersion "16.0"
[Setup]
AppId={{E31D0A15-6BA3-48B9-9BB7-B6FF71A77452}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\JARVIS NEXUS Stable
DisableProgramGroupPage=yes
OutputDir=dist-installer
OutputBaseFilename=JarvisNexusStable-v16-SourceSetup
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
PrivilegesRequired=lowest
WizardStyle=modern
[Files]
Source: "backend\*"; DestDir: "{app}\backend"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__,*.pyc,*.db,*.sqlite"
Source: "desktop\*"; DestDir: "{app}\desktop"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "node_modules,__pycache__,*.db"
Source: "models\*"; DestDir: "{app}\models"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "tools\*"; DestDir: "{app}\tools"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__"
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "jarvis.env.example"; DestDir: "{app}"; Flags: ignoreversion
Source: "SETUP_WINDOWS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "START_JARVIS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "START_STABLE_SUPERVISED_WINDOWS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "RUN_STABLE_VALIDATION.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "STABLE_README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "FEATURE_STATUS_STABLE.md"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{autoprograms}\JARVIS STABLE - Setup"; Filename: "{app}\SETUP_WINDOWS.bat"
Name: "{autoprograms}\JARVIS STABLE - Start"; Filename: "{app}\START_JARVIS.bat"
Name: "{autoprograms}\JARVIS STABLE - Diagnostics"; Filename: "{app}\RUN_STABLE_VALIDATION.bat"
[Run]
Filename: "{app}\SETUP_WINDOWS.bat"; Description: "Install required Python and Node dependencies (requires Internet)"; Flags: postinstall shellexec skipifsilent unchecked
