; Installer of Molt, for Inno Setup 6.
; Build: iscc /DAppVersion=2.0.0 installer\molt.iss   (after PyInstaller made dist\Molt)
#if Ver < EncodeVer(6,5,0)
  #error The installer of Molt needs Inno Setup 6.5 or later (for PNG wizard images).
#endif
; The AppId and the taskbar ID below must never change between versions.

#define AppName "Molt"
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef FileVersion
  #define FileVersion "0.0.0.0"
#endif
#define AppPublisher "Vince Retutal"
#define AppExeName "Molt.exe"
#define AppId "{{df924020-58b3-4b56-8277-7dccc4d97f15}"
#define AppUserModelID "VinceRetutal.Molt"
#ifndef SourceDir
  #define SourceDir "..\dist\Molt"
#endif

[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppComments=The folder with your devices and undo files is %LOCALAPPDATA%\Molt. The uninstaller keeps it.
AppPublisherURL=https://github.com/kapoyhimousername/molt
AppSupportURL=https://github.com/kapoyhimousername/molt
AppCopyright=© 2026 Vince Retutal
VersionInfoVersion={#FileVersion}
VersionInfoCompany={#AppPublisher}
VersionInfoDescription=Molt Setup
VersionInfoProductName={#AppName}
VersionInfoProductVersion={#FileVersion}
VersionInfoProductTextVersion={#AppVersion}
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
; "Only for me" is the default. The dialog lets the user choose all users instead.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
UsedUserAreasWarning=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Windows 11 or later
MinVersion=10.0.22000
OutputDir=output
OutputBaseFilename=Molt-{#AppVersion}-win-x64-setup
SetupIconFile=..\assets\icons\Molt.ico
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName}
WizardStyle=modern
; Inno Setup picks the size that fits the display scaling. PNG needs Inno Setup 6.5 or later.
WizardImageFile=..\assets\installer\wizard-202x386.png,..\assets\installer\wizard-269x515.png,..\assets\installer\wizard-336x643.png,..\assets\installer\wizard-403x772.png,..\assets\installer\wizard-430x824.png,..\assets\installer\wizard-498x953.png,..\assets\installer\wizard-534x1022.png
WizardSmallImageFile=..\assets\installer\wizard-small-58.png,..\assets\installer\wizard-small-77.png,..\assets\installer\wizard-small-97.png,..\assets\installer\wizard-small-116.png,..\assets\installer\wizard-small-124.png,..\assets\installer\wizard-small-143.png,..\assets\installer\wizard-small-159.png
Compression=lzma2/max
SolidCompression=yes
; Tells Explorer to refresh icons after installing, so no Explorer restart is needed.
ChangesAssociations=yes
CloseApplications=yes
RestartApplications=no
#ifdef Signed
; Sign-Release.ps1 passes the "moltsign" command, which signs the installer and its uninstaller.
SignTool=moltsign
SignedUninstaller=yes
#endif

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
#ifdef PublisherCert
Name: "trustcert"; Description: "Trust the publisher certificate on this PC (recommended). Windows then knows that Molt comes from Vince Retutal and has not been changed. For an install only for you, Windows asks you to confirm."
#endif

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
#ifdef PublisherCert
Source: "{#PublisherCert}"; DestDir: "{app}"; DestName: "Publisher.cer"; Flags: ignoreversion
#endif

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"; AppUserModelID: "{#AppUserModelID}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; AppUserModelID: "{#AppUserModelID}"; Tasks: desktopicon

[UninstallRun]
; An ADB server that Molt started would keep files of the program folder in use.
Filename: "{localappdata}\Molt\platform-tools\adb.exe"; Parameters: "kill-server"; Flags: runhidden skipifdoesntexist; RunOnceId: "StopAdb"

[Run]
#ifdef PublisherCert
; Trusted Publishers: Windows accepts code signed by this certificate. Root: Windows trusts the certificate
; itself (it signs itself). For "Only for me" these go to your own stores, and Windows asks you to confirm the
; Root step. For all users they go to the machine stores, which the installer may change as an administrator.
Filename: "{sys}\certutil.exe"; Parameters: "{code:StoreScope} -f -addstore TrustedPublisher ""{app}\Publisher.cer"""; StatusMsg: "Trusting the publisher certificate..."; Flags: runhidden waituntilterminated; Tasks: trustcert
Filename: "{sys}\certutil.exe"; Parameters: "{code:StoreScope} -f -addstore Root ""{app}\Publisher.cer"""; StatusMsg: "Trusting the publisher certificate..."; Flags: runhidden waituntilterminated; Tasks: trustcert
#endif
Filename: "{app}\{#AppExeName}"; Description: "Start Molt"; Flags: nowait postinstall skipifsilent

#ifdef PublisherCert
[Code]
function StoreScope(Param: String): String;
begin
  if IsAdminInstallMode then
    Result := ''
  else
    Result := '-user';
end;
#endif
