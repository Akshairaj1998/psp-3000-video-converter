#define AppName "Pocket Video Converter"
#define AppVersion "1.0.3"
#define AppExeName "Pocket Video Converter.exe"
#define AppUserModelId "PSPConverter.VideoConverter"

[Setup]
AppId={{0195B61A-EBE2-46DE-A71C-8BA9C609B270}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName={#AppName}
LicenseFile=LICENSE
InfoAfterFile=packaging\INSTALL-NOTES.txt
UninstallDisplayIcon={app}\video-loop-app.ico
SetupIconFile=assets\video-loop.ico
OutputDir=dist
OutputBaseFilename=Pocket-Video-Converter-Setup
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "dist\{#AppName}\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\{#AppName}\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "assets\video-loop.ico"; DestDir: "{app}"; DestName: "video-loop-app.ico"; Flags: ignoreversion
Source: "packaging\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\Pocket-Video-Converter-Source.zip"; DestDir: "{app}\source"; Flags: ignoreversion

[InstallDelete]
Type: files; Name: "{app}\PSP Video Converter.exe"
Type: files; Name: "{app}\source\PSP-Video-Converter-Source.zip"
Type: files; Name: "{autodesktop}\PSP Video Converter.lnk"
Type: files; Name: "{autoprograms}\PSP Video Converter.lnk"
Type: files; Name: "{autoprograms}\PSP Video Converter Source and licenses.lnk"

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\video-loop-app.ico"; AppUserModelID: "{#AppUserModelId}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\video-loop-app.ico"; AppUserModelID: "{#AppUserModelId}"; Tasks: desktopicon
Name: "{autoprograms}\{#AppName} Source and licenses"; Filename: "{app}\licenses\THIRD-PARTY.txt"

[UninstallDelete]
Type: files; Name: "{app}\ffmpeg_bin\ffmpeg.exe"
Type: files; Name: "{app}\ffmpeg_bin\ffprobe.exe"
Type: files; Name: "{app}\ffmpeg_bin\ffmpeg_download.zip"
Type: dirifempty; Name: "{app}\ffmpeg_bin"

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent
