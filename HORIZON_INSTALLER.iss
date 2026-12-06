; JARVIS HORIZON v13 source installer recipe. Compile only on Windows using Inno Setup 6.
; This bundles the source tree and voice model but NOT Python/Node/Ollama runtimes.
#define AppName "J.A.R.V.I.S. NEXUS HORIZON"
#define AppVersion "13.0"
[Setup]
AppId={{EA23455D-BC98-4265-A6F6-7D53FA324135}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\JARVIS-HORIZON
DefaultGroupName=JARVIS HORIZON
PrivilegesRequired=lowest
OutputDir=builds
OutputBaseFilename=JARVIS_HORIZON_v13_SOURCE_Setup
Compression=lzma2
SolidCompression=yes
DisableProgramGroupPage=yes

[Files]
Source: "*"; DestDir: "{app}"; Excludes: ".venv\*,data\*,desktop\node_modules\*,*.db,*.sqlite,jarvis.env,*.log,*_PREVIEW.png,builds\*"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\JARVIS HORIZON Setup"; Filename: "{app}\SETUP_WINDOWS.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\JARVIS HORIZON"; Filename: "{app}\START_JARVIS.bat"; WorkingDir: "{app}"

[Run]
Filename: "{app}\SETUP_WINDOWS.bat"; Description: "Install Python and Electron dependencies now (requires internet and local Python/Node installations)"; Flags: postinstall shellexec skipifsilent unchecked
