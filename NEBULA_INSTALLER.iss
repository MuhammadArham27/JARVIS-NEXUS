; JARVIS NEBULA v14 source installer recipe, Windows / Inno Setup 6 only.
; NOT a self-contained executable; Python/Node/Ollama setup remains separate.
#define AppName "J.A.R.V.I.S. NEXUS NEBULA"
#define AppVersion "14.0"
[Setup]
AppId={{F634D143-8BE3-41DF-92B6-5B9E17F68401}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\JARVIS-NEBULA
DefaultGroupName=JARVIS NEBULA
PrivilegesRequired=lowest
OutputDir=builds
OutputBaseFilename=JARVIS_NEBULA_v14_SOURCE_Setup
Compression=lzma2
SolidCompression=yes
DisableProgramGroupPage=yes
[Files]
Source: "*"; DestDir: "{app}"; Excludes: ".venv\*,data\*,desktop\node_modules\*,*.db,*.sqlite,jarvis.env,*.log,*_PREVIEW.png,builds\*,*.jhe,*.key,*.pem,*.pfx"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\JARVIS NEBULA Setup"; Filename: "{app}\SETUP_WINDOWS.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\JARVIS NEBULA"; Filename: "{app}\START_JARVIS.bat"; WorkingDir: "{app}"
[Run]
Filename: "{app}\SETUP_WINDOWS.bat"; Description: "Set up local dependencies (Python/Node must already be installed; internet required)"; Flags: postinstall shellexec skipifsilent unchecked
