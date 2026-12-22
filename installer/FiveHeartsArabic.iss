; Five Hearts Under One Roof - Arabic Localization installer
; Requires Inno Setup 6 (ISCC.exe). Compile from the installer folder:
;   ISCC.exe FiveHeartsArabic.iss

#define MyAppName "Five Hearts Under One Roof - Arabic Localization"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "FiveHearts Arabic Localization"
#define MyAppURL "https://github.com/RenCopp/Five-Hearts-Arabic"

[Setup]
AppId={{7F1B2D7E-4C11-4B8A-9E8B-5A2A1D0C3F10}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={code:GetGameDir}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
DisableDirPage=no
AllowNoIcons=yes
LicenseFile=LICENSE.txt
OutputDir=..\dist
OutputBaseFilename=FiveHeartsArabic-Setup-{#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
MinVersion=10.0
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\MilkGame.exe
ShowLanguageDialog=auto
LanguageDetectionMethod=locale

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; BepInEx 5.4.23.6 x64 loader (only added files; original game files are never modified)
Source: "..\plugin\vendor\bepinex\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Arabic plugin: DLL + runtime data (512 scripts + strings) + Noto Sans Arabic fonts
Source: "..\plugin\dist\FiveHeartsArabic.dll"; DestDir: "{app}\BepInEx\plugins\FiveHeartsArabic"; Flags: ignoreversion
Source: "..\plugin\dist\data\*"; DestDir: "{app}\BepInEx\plugins\FiveHeartsArabic\data"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\plugin\dist\fonts\*"; DestDir: "{app}\BepInEx\plugins\FiveHeartsArabic\fonts"; Flags: ignoreversion recursesubdirs createallsubdirs
; Documentation and manual rollback helper
Source: "..\README.md"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion
Source: "..\reports\style_guide.md"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion
Source: "..\reports\rollback.md"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion
Source: "..\reports\original_files_hashes.tsv"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion
Source: "..\tools\rollback.ps1"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion
Source: "..\glossary\glossary.csv"; DestDir: "{app}\ArabicLocalization"; Flags: ignoreversion

[Icons]
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{group}\README - Arabic Localization"; Filename: "{app}\ArabicLocalization\README.md"
Name: "{group}\Arabic Localization folder"; Filename: "{app}\ArabicLocalization"
Name: "{autodesktop}\README - Arabic Localization"; Filename: "{app}\ArabicLocalization\README.md"; Tasks: desktopicon

[Run]
Filename: "{app}\ArabicLocalization\README.md"; Description: "View README (Arabic localization)"; Flags: shellexec nowait postinstall skipifsilent
Filename: "{app}\MilkGame.exe"; Description: "{cm:LaunchProgram,Five Hearts Under One Roof}"; Flags: nowait postinstall skipifsilent unchecked

[UninstallDelete]
Type: filesandordirs; Name: "{app}\BepInEx"
Type: filesandordirs; Name: "{app}\ArabicLocalization"

[Code]
function NormalizePath(S: string): string;
begin
  StringChangeEx(S, '\\', '\', True);
  StringChangeEx(S, '/', '\', True);
  Result := S;
end;

function ExtractQuotedAfter(Line, Key: string): string;
var
  p, q: Integer;
  rest: string;
begin
  Result := '';
  p := Pos(LowerCase(Key), LowerCase(Line));
  if p = 0 then Exit;
  rest := Copy(Line, p + Length(Key), Length(Line));
  p := Pos('"', rest);
  if p = 0 then Exit;
  rest := Copy(rest, p + 1, Length(rest));
  q := Pos('"', rest);
  if q = 0 then Exit;
  Result := Copy(rest, 1, q - 1);
end;

function FindGameDir(): string;
var
  steamPath, vdf, cand, lib: string;
  lines: TArrayOfString;
  i: Integer;
begin
  Result := '';
  if RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', steamPath) or
     RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', steamPath) or
     RegQueryStringValue(HKLM, 'SOFTWARE\Valve\Steam', 'InstallPath', steamPath) then
  begin
    steamPath := NormalizePath(steamPath);
    cand := AddBackslash(steamPath) + 'steamapps\common\Five Hearts Under One Roof';
    if FileExists(AddBackslash(cand) + 'MilkGame.exe') then
    begin
      Result := cand;
      Exit;
    end;
    vdf := AddBackslash(steamPath) + 'steamapps\libraryfolders.vdf';
    if LoadStringsFromFile(vdf, lines) then
    begin
      for i := 0 to GetArrayLength(lines) - 1 do
      begin
        lib := ExtractQuotedAfter(lines[i], '"path"');
        if lib <> '' then
        begin
          lib := NormalizePath(lib);
          cand := AddBackslash(lib) + 'steamapps\common\Five Hearts Under One Roof';
          if FileExists(AddBackslash(cand) + 'MilkGame.exe') then
          begin
            Result := cand;
            Exit;
          end;
        end;
      end;
    end;
  end;
  cand := 'D:\SteamLibrary\steamapps\common\Five Hearts Under One Roof';
  if FileExists(AddBackslash(cand) + 'MilkGame.exe') then
  begin
    Result := cand;
    Exit;
  end;
  cand := 'C:\Program Files (x86)\Steam\steamapps\common\Five Hearts Under One Roof';
  if FileExists(AddBackslash(cand) + 'MilkGame.exe') then
  begin
    Result := cand;
    Exit;
  end;
  Result := 'C:\Program Files (x86)\Steam\steamapps\common\Five Hearts Under One Roof';
end;

function GetGameDir(Param: string): string;
begin
  Result := FindGameDir();
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    if not FileExists(ExpandConstant('{app}\MilkGame.exe')) then
      MsgBox('MilkGame.exe was not found in the selected folder. Please choose the folder that contains MilkGame.exe, then run the installer again.', mbError, MB_OK);
  end;
end;
