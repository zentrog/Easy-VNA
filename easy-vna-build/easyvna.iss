; Installationsprogramm fuer Easy-VNA PC (Inno Setup 6). GPL v3 oder neuer.
; Vorher bauen und paket_windows.py ausfuehren. Stage = Ordner mit Programm, Lizenzen und Herkunft.
#ifndef Stage
  #define Stage "dist\Easy-VNA"
#endif
#define Version "1.2"

[Setup]
AppId={{6F1C3B52-9E0A-4F6B-9C1D-EA5E7A2B4D10}
AppName=Easy-VNA
AppVersion={#Version}
AppPublisher=Andreas Bodyn, DO1ANB
AppPublisherURL=https://github.com/zentrog/Easy-VNA
DefaultDirName={localappdata}\Programs\Easy-VNA
DefaultGroupName=Easy-VNA
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile={#Stage}\lizenzen\GPL-3.0.txt
OutputDir=ausgabe
OutputBaseFilename=Easy-VNA-Setup-{#Version}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
UninstallDisplayIcon={app}\Easy-VNA.exe
UninstallDisplayName=Easy-VNA

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; alte Programmbibliotheken entfernen, damit nach einem Update nichts Veraltetes liegen bleibt
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#Stage}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Easy-VNA PC"; Filename: "{app}\Easy-VNA.exe"
Name: "{group}\Easy-VNA deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Easy-VNA PC"; Filename: "{app}\Easy-VNA.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Easy-VNA.exe"; Description: "Easy-VNA PC starten"; Flags: nowait postinstall skipifsilent
