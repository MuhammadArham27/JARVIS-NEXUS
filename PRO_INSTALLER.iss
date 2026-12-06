; PRO v18 SOURCE-BASED installer. Does not embed Python, Node, Ollama, or Windows Hello drivers.
; Build on a licensed/configured Windows system with Inno Setup 6.
#define MyAppName "J.A.R.V.I.S. NEXUS PRO"
#define MyAppVersion "18.0"
[Setup]
AppId={{0E25F825-C13A-42A9-8762-DA97A659E0DE}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\JARVIS NEXUS PRO
DisableProgramGroupPage=yes
OutputDir=dist-installer
OutputBaseFilename=JarvisNexusPRO-v18-SourceInstaller
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
PrivilegesRequired=lowest
WizardStyle=modern
UninstallDisplayIcon={app}\desktop\eclipse-tray.png
[Files]
Source: "backend\*"; DestDir: "{app}\backend"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__,*.pyc,*.db,*.sqlite,*.sqlite3"
Source: "desktop\*"; DestDir: "{app}\desktop"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "node_modules,dist,__pycache__,*.db,.vite"
Source: "models\*"; DestDir: "{app}\models"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "tools\*"; DestDir: "{app}\tools"; Flags: recursesubdirs createallsubdirs ignoreversion; Excludes: "__pycache__"
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "jarvis.env.example"; DestDir: "{app}"; Flags: ignoreversion
Source: "SETUP_WINDOWS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "START_JARVIS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "RUN_PRO_VALIDATION_WINDOWS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "START_PRO_STRICT_AUTH_WINDOWS.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "PRO_README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "PRO_FEATURE_MATRIX.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "PRO_SECURITY.md"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{autoprograms}\JARVIS PRO - Setup Dependencies"; Filename: "{app}\SETUP_WINDOWS.bat"
Name: "{autoprograms}\JARVIS PRO - Start"; Filename: "{app}\START_JARVIS.bat"
Name: "{autoprograms}\JARVIS PRO - Strict Authentication"; Filename: "{app}\START_PRO_STRICT_AUTH_WINDOWS.bat"
Name: "{autoprograms}\JARVIS PRO - Diagnostics"; Filename: "{app}\RUN_PRO_VALIDATION_WINDOWS.bat"
[Run]
Filename: "{app}\SETUP_WINDOWS.bat"; Description: "Configure Python/Node dependencies (requires Internet; user initiated)"; Flags: postinstall shellexec skipifsilent unchecked
