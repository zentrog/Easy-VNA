; Installationsprogramm fuer Easy-VNA PC (Inno Setup 6). GPL v3 oder neuer.
; Vorher bauen (bauen.py). Stage = Ordner mit Programm, Lizenzen und Herkunft.
#ifndef Stage
  #define Stage "dist\Easy-VNA"
#endif
#define Version "1.10"
#ifndef Kennung
  #define Kennung "6F1C3B52-9E0A-4F6B-9C1D-EA5E7A2B4D10"
#endif

[Setup]
AppId={{{#Kennung}}
AppName=Easy-VNA
AppVersion={#Version}
AppVerName=Easy-VNA {#Version}
AppPublisher=Andreas Bodyn, DO1ANB
AppPublisherURL=https://github.com/zentrog/Easy-VNA
AppSupportURL=https://github.com/zentrog/Easy-VNA/issues
AppUpdatesURL=https://github.com/zentrog/Easy-VNA/releases
AppCopyright=GPL v3 oder neuer
VersionInfoVersion={#Version}.0.0
VersionInfoCompany=Andreas Bodyn, DO1ANB
VersionInfoDescription=Easy-VNA Installationsprogramm
VersionInfoProductName=Easy-VNA
DefaultDirName={autopf}\Easy-VNA
DefaultGroupName=Easy-VNA
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; alle Schritte zeigen, der Zielordner ist immer waehlbar
DisableWelcomePage=no
DisableDirPage=no
DisableProgramGroupPage=yes
DisableReadyPage=no
LicenseFile={#Stage}\lizenzen\GPL-3.0.txt
InfoBeforeFile=hinweise.txt
OutputDir=ausgabe
OutputBaseFilename=Easy-VNA-Setup-{#Version}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
WizardSizePercent=110
SetupIconFile=art\easyvna.ico
WizardImageFile=art\seite1.bmp,art\seite2.bmp
WizardSmallImageFile=art\klein1.bmp,art\klein2.bmp
CloseApplications=yes
ChangesAssociations=yes
UninstallDisplayIcon={app}\zeichen.ico
UninstallDisplayName=Easy-VNA

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[Messages]
de.WelcomeLabel1=Willkommen bei Easy-VNA
de.WelcomeLabel2=Dieser Assistent installiert Easy-VNA [name/ver] auf deinem Computer.%n%nAntennen, Kabel und Filter messen und verstehen.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; alte Programmbibliotheken entfernen, damit nach einem Update nichts Veraltetes liegen bleibt
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#Stage}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Easy-VNA PC"; Filename: "{app}\Easy-VNA.exe"; IconFilename: "{app}\zeichen.ico"
Name: "{group}\Easy-VNA deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Easy-VNA PC"; Filename: "{app}\Easy-VNA.exe"; IconFilename: "{app}\zeichen.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\Easy-VNA.exe"; Description: "Easy-VNA PC starten"; Flags: nowait postinstall skipifsilent
; Update aus dem Programm heraus: still installiert, danach wieder starten
Filename: "{app}\Easy-VNA.exe"; Flags: nowait; Check: NeuStarten

[Code]
function NeuStarten: Boolean;
begin
  Result := WizardSilent and (ExpandConstant('{param:NEUSTART|0}') = '1');
end;

function SchonDa: Boolean;
var
  Schluessel: String;
begin
  Schluessel := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{{#Kennung}}_is1';
  Result := RegKeyExists(HKCU, Schluessel) or RegKeyExists(HKLM, Schluessel);
end;

// Beim Drueberinstallieren ist alles schon entschieden: Ordner und Verknuepfungen bleiben
function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := SchonDa and (PageID <> wpFinished);
end;
