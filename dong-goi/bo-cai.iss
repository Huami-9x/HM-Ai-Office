; Bộ cài HM Ai Office cho Windows (Inno Setup 6). Chạy qua dong_bo_cai.py, tệp đó xếp sẵn thư mục tam\app.
#ifndef PhienBan
  #error Chạy dong_bo_cai.py thay vì mở thẳng tệp này
#endif

[Setup]
; AppId là danh tính của app trên máy người dùng: đổi là bản mới cài thành một app khác, không nâng được bản cũ
AppId={{6F0B4C1E-2D57-4A8B-9C3E-8A41D7E5B260}
AppName=HM Ai Office
AppVersion={#PhienBan}
AppVerName=HM Ai Office {#PhienBan}
AppPublisher=Huami-9x
AppPublisherURL=https://github.com/Huami-9x/HM-Ai-Office
AppMutex=HM-Ai-Office-dang-chay
VersionInfoVersion={#PhienBan}
; cài cho riêng tài khoản Windows này: không hỏi quyền quản trị, và app ghi được dữ liệu cạnh chay.py
PrivilegesRequired=lowest
DefaultDirName={autopf}\HM Ai Office
DirExistsWarning=no
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputBaseFilename=HM-Ai-Office-Setup-{#PhienBan}
SetupIconFile=..\giao_dien\logo.ico
UninstallDisplayIcon={app}\giao_dien\logo.ico
UninstallDisplayName=HM Ai Office
WizardStyle=modern dynamic
WizardSmallImageFile=..\giao_dien\logo.png
WizardSmallImageFileDynamicDark=..\giao_dien\logo.png
Compression=lzma2/max
SolidCompression=yes

[Languages]
Name: "vi"; MessagesFile: "compiler:Default.isl,viet.isl"

[Tasks]
Name: "desktop"; Description: "Tạo biểu tượng trên màn hình Desktop"

[InstallDelete]
Type: filesandordirs; Name: "{app}\vanphong"; Check: DaCai
Type: filesandordirs; Name: "{app}\giao_dien"; Check: DaCai
Type: filesandordirs; Name: "{app}\python"; Check: DaCai

[Files]
Source: "tam\app\*"; Excludes: "\ky-nang"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs
; kho kỹ năng có cả kỹ năng người dùng thêm hoặc sửa
Source: "tam\app\ky-nang\*"; DestDir: "{app}\ky-nang"; Flags: ignoreversion recursesubdirs comparetimestamp uninsneveruninstall

[Icons]
Name: "{autoprograms}\HM Ai Office"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\chay.py"""; WorkingDir: "{app}"; IconFilename: "{app}\giao_dien\logo.ico"; Comment: "Trưởng nhóm và nhân viên AI"; AppUserModelID: "VanPhongAI"
Name: "{autodesktop}\HM Ai Office"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\chay.py"""; WorkingDir: "{app}"; IconFilename: "{app}\giao_dien\logo.ico"; Comment: "Trưởng nhóm và nhân viên AI"; AppUserModelID: "VanPhongAI"; Tasks: desktop

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\chay.py"""; WorkingDir: "{app}"; Description: "Mở HM Ai Office"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\vanphong"
Type: filesandordirs; Name: "{app}\giao_dien"
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\__pycache__"

[Code]
var
  XoaDuLieu: Boolean;

function DaCai: Boolean;
begin
  Result := FileExists(ExpandConstant('{app}\unins000.exe')) and FileExists(ExpandConstant('{app}\python\pythonw.exe'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  App: String;
begin
  App := ExpandConstant('{app}');
  if not DaCai and (FileExists(App + '\chay.py') or DirExists(App + '\vanphong') or DirExists(App + '\giao_dien') or DirExists(App + '\python')) then
    Result := 'Thư mục này đang có bản zip của HM Ai Office hoặc phần mềm khác:' + #13#10 + App + #13#10#13#10 +
              'Hãy bấm Quay lại rồi chọn một thư mục khác.';
end;

{ Người đang dùng bản zip có thể có sẵn lối tắt cùng tên: đổi tên lối tắt đó thay vì đè mất }
procedure GiuLoiTatCu(LoiTat: String);
begin
  if FileExists(LoiTat + '.lnk') then
    RenameFile(LoiTat + '.lnk', LoiTat + ' (bản zip cũ).lnk');
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssInstall) and not DaCai then
  begin
    GiuLoiTatCu(ExpandConstant('{autoprograms}\HM Ai Office'));
    if WizardIsTaskSelected('desktop') then
      GiuLoiTatCu(ExpandConstant('{autodesktop}\HM Ai Office'));
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  App: String;
  Sach: Boolean;
begin
  App := ExpandConstant('{app}');
  if CurUninstallStep = usUninstall then
    XoaDuLieu := SuppressibleMsgBox('Xóa luôn dữ liệu của app?' + #13#10#13#10 +
      'Gồm cài đặt, tài khoản AI đã thêm, đăng nhập trong trình duyệt riêng và kho kỹ năng. Xóa rồi không lấy lại được.' + #13#10#13#10 +
      'Chọn No để giữ lại, sau này cài lại là dùng tiếp.' + #13#10 +
      'Thư mục dự án của bạn không bị đụng tới, dù chọn gì.', mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES;
  if (CurUninstallStep = usPostUninstall) and XoaDuLieu then
  begin
    Sach := DelTree(App + '\du-lieu', True, True, True);
    Sach := DelTree(App + '\ky-nang', True, True, True) and Sach;
    RemoveDir(App);
    if DirExists(App + '\du-lieu') or not Sach then
      SuppressibleMsgBox('Còn vài tệp chưa xóa được, bạn có thể tự xóa thư mục này:' + #13#10 + App, mbInformation, MB_OK, IDOK);
  end;
end;
