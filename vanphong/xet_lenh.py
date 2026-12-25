"""Xếp loại lệnh nhân viên xin chạy: chỉ xem (app cho qua), thường (trưởng nhóm duyệt), nhạy cảm (luôn hỏi người dùng).

Ra ngoài thư mục của việc để đọc, để chạy, hoặc tạo và xóa tệp tạm là "thường". Xóa hay ghi thứ khác ở ngoài là nhạy cảm.

Đây là lưới lọc theo mặt chữ, không đọc được ý của script. Vì vậy lệnh "thường" vẫn phải qua mắt trưởng nhóm,
và chỉ lệnh khớp hết danh sách XEM mới được tự cho qua. Không chắc thì rơi về phía hỏi nhiều hơn.
"""

import os
import re
import tempfile
from pathlib import Path

from .tai_lieu import trong

# chỗ một lệnh có thể bắt đầu: đầu dòng, sau dấu nối, trong ngoặc, hoặc sau vỏ lồng nhau
DAU = r"(?:^|[;&|\n({\"'`]|\s/c\s|\bxargs\s|-exec\s|\s-c\s|-command\s|\bsudo\s)\s*"
XOA = re.compile(DAU + r"(?:rm|del|erase|rd|rmdir|ri|unlink|shred)\b(?!\s*=|\.(?!exe\b))"  # "rm = ...", "rm.get()" là code
                r"|\b(?:Remove-Item|Clear-Content|Clear-RecycleBin|rmtree|os\.(?:remove|unlink|rmdir))\b"
                r"|\.unlink\(|\brimraf\b|\s-delete\b"
                r"|\b(?:rmSync|unlinkSync|rmdirSync|removedirs)\b|\.(?:rm|rmdir)\(|::Delete\(", re.I)  # Node, .NET
TIEN, DOI_MAY, GUI = "thanh toán hoặc chuyển tiền", "đổi cài đặt máy hoặc tắt chương trình khác", "gửi hoặc tải dữ liệu qua mạng"
GHI_NGOAI = "ghi tệp ở ngoài thư mục của việc"
CAI, TAI, MAT_KHAU = "cài phần mềm vào máy", "tải dữ liệu từ mạng", "đụng tới mật khẩu hoặc tài khoản"
# hai loại này nút gạt "Tự duyệt" cho qua; gỡ phần mềm thì vẫn hỏi
GO = re.compile(r"\b(?:uninstall|remove|purge)\b", re.I)
NHAY_CAM = [(ly_do, re.compile(mau, re.I)) for ly_do, mau in (
    (TIEN, r"\bsk_live_|\b(?:api\.stripe|paypal|vnpay|momo|zalopay|payos|checkout\.stripe)\.(?:com|vn)\b"
                                   r"|\bstripe\s+(?:\w+\s+)?(?:charges|payment_intents|payouts|refunds|transfers|subscriptions|trigger)\b"),
    (CAI, r"\b(?:winget|choco|scoop|msiexec|pipx|apt|apt-get|brew)\b|\bInstall-(?:Module|Package|Script)\b"
                             r"|\buv\s+(?:tool|python)\s+install\b|\s--(?:system|user|break-system-packages)(?![\w-])"
                             r"|\b(?:npm|pnpm|yarn|bun)\b[^;&|\n]*\s(?:-g|--global|global)\b|\b(?:cargo|go|gem)\s+install\b"),
    (DOI_MAY,
     DAU + r"(?:reg(?:\.exe)?\s+(?:add|delete|import|copy|load|unload|save|restore)\b|(?:sc|kill|format|setx|attrib)(?:\.exe)?\s(?!\s*=))"  # "sc = ..." và "x.shutdown()" là code, không phải lệnh Windows
     r"|\b(?:schtasks|netsh|bcdedit|icacls|takeown|diskpart|taskkill|(?<!\.)(?<!def )shutdown|winreg|runas|sudo)\b"
     r"|\b(?:Set-ItemProperty|New-ItemProperty|Set-ExecutionPolicy|Stop-Process|Stop-Service|Start-Service|New-Service"
     r"|Restart-Computer|Stop-Computer|Register-ScheduledTask|SetEnvironmentVariable)\b|\$PROFILE\b"
     r"|\bpowercfg\b[^;&|\n]*\s[/-](?:s|x|h|change|set)"),
    (GUI,
     r"\b(?:ssh|scp|sftp|ftp|rsync|twine|ncat|Start-BitsTransfer|certutil|bitsadmin)\b|\b(?:npm|yarn|pnpm|uv|cargo)\s+publish\b"
     r"|\bdocker\s+push\b|" + DAU + r"gh\s|\b(?:requests|httpx)\.(?:post|put|patch|delete)\b|\bupload_(?:file|folder)\b|\bwebhook\b"),
    (MAT_KHAU,
     r"(?<!\w)\.env\b|(?<![$\w{])env:|\.(?:ssh|aws|npmrc|netrc|pypirc|claude|codex|gemini(?![\\/]+antigravity-cli[\\/]+brain[\\/]))\b|\bid_(?:rsa|ed25519)\b"
     r"|\b(?:passwords?|credentials?|secrets?|api[_-]?keys?|cmdkey|keyring|auth\.json)\b"),
    ("lệnh bị che nội dung",
     r"\s-e(?:nc|ncodedcommand)?\s+[A-Za-z0-9+/=]{24,}"
     r"|\b(?:powershell|pwsh)(?:\.exe)?[\"']?(?:\s+[-/](?!(?:f|fi|fil|file|c|co|com|comm|comma|comman|command)\b)\w+(?::\S+)?(?:\s+(?![-/])(?:\"[^\"]*\"|'[^']*'|[^\s;&|\"']+))?)*\s+[-/]e(?:c|n[a-z]*)?(?=[\s:])"  # PowerShell nhận mọi cách viết tắt của -EncodedCommand
     r"|\b(?:Invoke-Expression|iex|FromBase64String|b64decode)\b"
     r"|(?<!\|)\|\s*(?:sh|bash|powershell|cmd)\b"),
)]
NGOAI = re.compile(
     r"(?<![A-Za-z0-9_])[A-Za-z]:[\\/]|(?:^|[;&|\n])\s*[A-Za-z]:\s*(?=$|[;&|\n])|(?<![\w.])\.\.(?=[\\/\s\"';]|$)"
     r"|\b(?:cd|pushd|Set-Location|ls|dir|cat|type|Get-Content|Get-ChildItem)\s+[\"']?(?:[\\/](?:[\s;\"'&|]|$)|[A-Za-z]:)"
     r"|\brm\s(?:[^;&|\n]*\s)?[\"']?/\w*[\"']?\*?(?=[\s;&|]|$)"  # rm -rf /, /c, /tmp
     r"|(?<![\w.:/\\])/(?:[a-z]|tmp|home|etc|usr|mnt|var|root)/|(?<![\w\\])\\\\\w|(?<!\w)~(?=[\\/\s]|$)|\$HOME\b"
     r"|\$\{?env:(?:USERPROFILE|HOME\w*|APPDATA|LOCALAPPDATA|TEMP|TMP|ProgramFiles|ProgramData|ALLUSERSPROFILE|SystemDrive|SystemRoot|windir|PUBLIC|OneDrive)\b"
     r"|\b(?:rm|del|erase|rd|rmdir|ri|Remove-Item|move|mv|copy|cp|xcopy|robocopy|Move-Item|Copy-Item|Set-Content|Add-Content|Out-File|New-Item|Clear-Content|Rename-Item"
     r"|ren|tee|touch|mkdir|md|mklink)(?:/\w+)*\s(?:[^;&|\n]*\s)?[\"']?\\[\w*]"  # del \Users\a, del/q \a: gốc ổ đĩa
     r"|\b(?:ri|Remove-Item|Move-Item|Copy-Item|Set-Content|Add-Content|Out-File|New-Item|Clear-Content|Rename-Item)\s(?:[^;&|\n]*\s)?[\"']?/[\w*]"  # PowerShell: /Users là gốc ổ đĩa
     r"|>\s*[\"']?(?:\\|/(?!dev/null))\w[\w-]*[\\/.]"  # chỉ bắt đường dẫn thật, không bắt chuỗi '<p>\n' hay r'>\s+' 
     r"|%(?:USERPROFILE|HOME\w*|APPDATA|LOCALAPPDATA|TEMP|TMP|(?:Common)?ProgramFiles(?:\(x86\))?|ProgramData|ALLUSERSPROFILE|SystemDrive|SystemRoot|windir|PUBLIC|OneDrive\w*)(?::[^%\s]*)?%|\bPath\.home\b|\bexpanduser\b|\b(?:HKLM|HKCU|HKEY_\w+)\b", re.I)
# tệp tạm có tên rõ ràng: "$env:TEMP\diag.py", %TEMP%\a.log
TEP_TAM = re.compile(r"(?:\$\{?env:TE?MP\}?|%TE?MP%)[\\/](?!\.\.)[\w-][\w.\-]*(?![\w.\-*?\\/])", re.I)
# tệp, thư mục có tên rõ ràng trong thư mục tạm, viết đủ đường dẫn: C:\Users\a\AppData\Local\Temp\x\y.log, /c/Users/..., /tmp/x
_O, _, _DUOI = tempfile.gettempdir().replace("\\", "/").strip("/").partition("/")
TAM_THAT = (rf"(?<![\w.:/\\])(?:(?:{re.escape(_O)}|/{re.escape(_O.rstrip(':'))})" + "".join(r"[\\/]+" + re.escape(x) for x in _DUOI.split("/") if x)
            + r"|/tmp)(?:[\\/]+[\w-][\w.\-]*)+(?![\w.\-*?$\\/])")
XOA_TAM = re.compile(rf"""(?:^|(?<=[;&\n]))[ \t]*rm(?:[ \t]+-[rf]+)*(?:[ \t]+(?:"{TAM_THAT}"|'{TAM_THAT}'|{TAM_THAT}))+[ \t]*(?=[;&\n]|$)""", re.I)
TAM_THAT = re.compile(TAM_THAT, re.I)
GHI = re.compile(r">|\b(?:Set-Content|Add-Content|Out-File|Move-Item|Rename-Item|Copy-Item|New-Item|mklink|mv|move|cp|copy|xcopy|robocopy|ren|tee|touch|mkdir"
                 r"|write_text|write_bytes)\b|\bopen\([^)]*,\s*['\"][wax]"
                 r"|\b(?:writeFile(?:Sync)?|appendFile(?:Sync)?|renameSync|copyFileSync|os\.(?:rename|replace))\b|::(?:WriteAll\w+|AppendAll\w+|Move|Copy)\(", re.I)
# đọc riêng tư: không để trưởng nhóm tự quyết
RIENG_TU = re.compile(r"[\\/](?:Documents|Desktop|Downloads|Pictures|Videos|Music|OneDrive)\b|User Data|[\\/](?:Firefox|Thunderbird|Zalo\w*|Telegram\w*)\b", re.I)
# bỏ một biến môi trường của riêng lệnh này: không đọc gì, không xóa tệp nào
BO_BIEN = re.compile(r"\bRemove-Item\s+(?:-(?:Literal)?Path\s+)?[\"']?Env:\w+[\"']?(?=\s*(?:[;\n]|$|-ErrorAction\b))", re.I)
PIP = re.compile(r"(?<!\buv )\bpip3?(?:\.exe)?\s+(?:install|uninstall)\b", re.I)
VENV = re.compile(r"(?:^|[\s\"'])(?:\.[\\/])?\.?(?:venv[\w-]*|env)[\\/]", re.I)
GUI_WEB = re.compile(r"\s(?:(?-i:-d|-F|-T)|--data[\w-]*|--form[\w-]*|--json|--upload-file|--post-\w+|-Body|-InFile|-Form)\b"
                     r"|(?:-X|--request|-Method|--method)[\s=:]*[\"']?(?:POST|PUT|PATCH|DELETE)"
                     r"|(?-i:\bcurl(?:\.exe)?\b[^;&|\n]*?\s-[A-Za-z#]*(?:[dFT]|X\s*[\"']?(?:POST|PUT|PATCH|DELETE)))", re.I)  # cờ viết liền: -sX, -sT, -Ftep=@a
TAI_WEB = re.compile(r"\b(?:curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\b", re.I)
# mức 3 của nút gạt "Tự duyệt": thư mục hệ thống thì khóa; tắt chương trình thì Trợ lý xét được; script tự tải tệp về thì khóa
HE_THONG = re.compile(r"Windows\b|System32|Program Files|ProgramData|AppData[\\/]+Roaming[\\/]+Microsoft|\b(?:HKLM|HKCU|HKEY_\w+)\b|\$\{?env:(?:SystemRoot|windir|ProgramFiles)|%(?:SystemRoot|windir|(?:Common)?ProgramFiles(?:\(x86\))?|ALLUSERSPROFILE)(?::[^%\s]*)?%", re.I)
CHAY_EXE = re.compile(r"""(?:^|(?<=[;&|\n]))\s*&?\s*["'][^"'\n]*\.exe["']""", re.I)  # chạy Chrome trong Program Files để chụp ảnh không phải là ghi vào đó
# chỉ xem cài đặt máy, không đổi gì (netsh wlan thì không: nó hiện được mật khẩu wifi)
XEM_MAY = re.compile(r"\b(?:sc(?:\.exe)?\s+(?:query|queryex|qc)\b|schtasks(?:\.exe)?\s+/query\b|netsh\s+(?!wlan\b)[\w \t]*?\bshow\b)", re.I)
# cài đặt của riêng tài khoản Windows này, đổi lại được: Trợ lý xét. Khóa dễ bị mã độc lợi dụng thì không.
_HKCU = r"""["']?(?:HKCU:?|HKEY_CURRENT_USER|Registry::HKEY_CURRENT_USER)[\\/](?![^;&|\n]*(?:Policies|Classes|Internet Settings|Command Processor|Defender|\\Run|Winlogon|Environment|\.\.))[^\s;&|"'\n]*"""
DAT_NHE = re.compile(rf"\breg(?:\.exe)?\s+add\s+{_HKCU}|\b(?:Set|New)-Item(?:Property)?\s+(?:-(?:Literal)?Path\s+)?{_HKCU}"
                     r"|\bsetx(?=\s)(?![^;&|\n]*(?:\s/[ms]\b|\bPATH\b))|\bpowercfg\b", re.I)
# bộ cài nằm trong dự án là do đội tự đóng gói (tải từ mạng về thì đã phải hỏi); nằm ở ngoài thì coi như đồ lạ
BO_CAI = re.compile(r"""(?:^|(?<=[;&|\n({`]))\s*(?:&\s*)?(?:(?:start|Start-Process|Add-AppxPackage|msiexec(?:\.exe)?)\s+)?(?:-(?:FilePath|Path)\s+|/(?:i|package)\s+)?"""
                    r"""(?P<tep>"[^"\n]*"|'[^'\n]*'|[^\s;&|<>"']+)""", re.I)
TEN_BO_CAI = re.compile(r"\.(?:msi|msix|msixbundle|appx|appxbundle)$|(?:setup|install)[^\\/]*\.exe$", re.I)
TAT_CT = re.compile(r"\b(?:taskkill|Stop-Process|kill)\b", re.I)
TAI_SCRIPT = re.compile(r"\burlretrieve\b|\bDownloadFile\b|\b(?:curl|wget|Invoke-WebRequest|iwr)\b", re.I)
HOST = re.compile(r"https?://([^/\s\"':]+)", re.I)
MANG_CODEX = re.compile(r"^Kết nối mạng: \w+://(\S+)\n")
KHO_THU_VIEN = {"pypi.org", "files.pythonhosted.org", "registry.npmjs.org", "registry.yarnpkg.com"}
# Cài từ kho chính thức: (lệnh, tên gói, cờ vô hại, cờ kèm một giá trị). Cờ lạ, địa chỉ web, tệp, kho khác thì không khớp nên vẫn khóa.
_KHONG_TEP = r"(?!.*\.(?:whl|zip|tgz|tar|gz|bz2|xz)$)"
KHO_CAI = {
    "winget": (r"winget(?:\.exe)?\s+install", r"\w[\w.+-]*", r"--id|-e|--exact|-h|--silent|--accept-(?:source|package)-agreements|--disable-interactivity", {"--source": r"winget|msstore", "-s": r"winget|msstore", "--scope": r"user|machine"}),
    "pip": (r"(?:(?:python3?|py)(?:\.exe)?\s+-m\s+)?pip3?(?:\.exe)?\s+install", _KHONG_TEP + r"[A-Za-z0-9][\w.-]*(?:\[[\w,-]+\])?(?:[=<>~!]=?[\w.*]+(?:,[=<>~!]=?[\w.*]+)*)?",
            r"-U|-q|--(?:user|upgrade|quiet|no-cache-dir|no-input|disable-pip-version-check|prefer-binary|break-system-packages)", {}),
    "npm": (r"npm(?:\.cmd)?\s+(?:install|i)", _KHONG_TEP + r"(?:@[\w.-]+/)?[A-Za-z0-9][\w.-]*(?:@[\w.^~-]+)?", r"-g|--global|-D|-S|-E|--(?:save(?:-dev|-exact)?|no-audit|no-fund|silent|ignore-scripts)", {}),
}
DOI_KHO = re.compile(r"index[-_]url|registry|\bPIP_|npm_config|\bconfig\s+set\b", re.I)  # đổi chỗ lấy gói
# Tải tệp về dự án: chỉ loại tệp không chạy được và không ai coi là cài đặt hay lời dặn (nên không có json, md, txt, zip)
DUOI_TAI = re.compile(r"\.(?:png|jpe?g|webp|gif|svg|ico|bmp|mp3|wav|ogg|flac|m4a|aac|mp4|webm|mov|mkv|ttf|otf|woff2?|glb|gltf|obj|fbx|stl|hdr|exr|csv|pdf|srt|vtt|ass)$", re.I)
CO_TAI = {  # (công cụ, cờ đứng một mình, cờ kèm một giá trị, cờ chỉ tệp đích); phân biệt hoa thường vì curl -F, -T là gửi đi
    "curl": (r"curl(?:\.exe)?", r"-[LsSf#]+|--(?:location|silent|show-error|fail|create-dirs|compressed|progress-bar)", r"-[mA]|--(?:retry|retry-delay|max-time|connect-timeout|user-agent)", r"-[LsSf]*o|--output"),
    "wget": (r"wget(?:\.exe)?", r"-q|-nv|-c|-nc|--(?:quiet|no-verbose|continue|no-clobber|show-progress)", r"-[tTU]|--(?:tries|timeout|user-agent)", r"-q?O|--output-document"),
    "iwr": (r"(?i:Invoke-WebRequest|iwr)", r"(?i:-Uri|-UseBasicParsing)", r"(?i:-UserAgent|-TimeoutSec|-MaximumRedirection|-ErrorAction)", r"(?i:-OutFile)"),
}
# Codex gói lệnh trong vỏ powershell hoặc bash
VO = re.compile(r"^\s*(?:\"[^\"]*(?:powershell|pwsh|bash)(?:\.exe)?\"|(?:\S*[\\/])?(?:powershell|pwsh|bash)(?:\.exe)?)\s+"
                r"(?:-NoProfile\s+|-NonInteractive\s+)*(?:-Command|-lc|-c)\s+(['\"])(.*)\1\s*$", re.I | re.S)

PY = r"(?:python3?|py|(?:\.[\\/])?\.?venv[\\/](?:Scripts|bin)[\\/]python)(?:\.exe)?"
XEM = re.compile(
    rf"(?:{PY}|node|npm|npx|pip|uv|git|java|go|cargo|dotnet|ffmpeg|pytest)(?:\.exe)?\s+(?:--version|-V|-v|version|--list)"
    r"|git\s+(?:status|diff|log|show|check-ignore|ls-files|rev-parse|blame)(?:\s.*)?"
    r"|git\s+(?:worktree|stash)\s+list(?:\s+--porcelain)?"
    r"|git\s+branch(?:\s+(?:--show-current|--list|-a|-v+|-r))*"
    r"|(?:echo|Write-Output|Write-Host|dir|ls|Get-ChildItem|type|cat|Get-Content|Select-String|findstr|grep|head|tail|wc"
    r"|Get-Command|where\.exe|which|Test-Path|pwd|Get-Location|cd|Set-Location|Select-Object|Measure-Object|Format-Table"
    r"|Format-List|Out-String|Get-Date|Get-FileHash)(?:\s.*)?"
    rf"|{PY}\s+-m\s+py_compile\s.+", re.I | re.S)
XEM_CAM = re.compile(r"[$(){}<>`%^@]|--output|--ext-diff|--textconv|--no-index|\s-O|(?:^|\s)[\"']?[\\/](?!\w(?:\s|$))")
TEP_CHAY = re.compile(r"[\w.\-\\/]+\.(?:py|js|mjs|cjs|ts|ps1|bat|cmd|sh|rb|toml)\b", re.I)
TEP_NGOAI = re.compile(r"(?<![\w])[A-Za-z]:[\\/][^\"'\n;|&<>]*?\.(?:py|js|mjs|cjs|ts|ps1|bat|cmd|sh|rb)\b", re.I)
KE_KHAI = ("pyproject.toml", "requirements.txt", "setup.py", "package.json")


def _bo_thu_muc(lenh: str, thu_muc: str) -> str:
    """Đường dẫn đầy đủ tới thư mục của việc đổi thành dấu chấm, còn lại mới là đường dẫn ra ngoài."""
    o, _, duoi = thu_muc.replace("\\", "/").strip("/").partition("/")
    mau = rf"(?:{re.escape(o)}|/{re.escape(o.rstrip(':'))})" + "".join(r"[\\/]+" + re.escape(x) for x in duoi.split("/") if x)
    return re.sub(mau + r"(?=[\\/\"'\s;)]|$)", ".", lenh, flags=re.I)


def dung_mat_khau(chu: str) -> bool:
    return any(mau.search(chu) for ly_do, mau in NHAY_CAM if ly_do == MAT_KHAU)


def xep_loai(lenh: str, thu_muc: str, cwd: str = "") -> tuple[str, str]:
    """("xem" | "thuong" | "nhay_cam", vì sao phải hỏi người dùng)"""
    loai, vi_sao = xet_het(lenh, thu_muc, cwd)
    return loai, vi_sao[0] if vi_sao else ""


def tu_duyet_duoc(lenh: str, thu_muc: str, cwd: str = "") -> bool:
    """Người dùng đã gạt "Tự duyệt": lệnh này chạy luôn được không. Xét hết mọi lý do, không chỉ lý do đầu tiên."""
    _, vi_sao = xet_het(lenh, thu_muc, cwd)
    if set(vi_sao) - {CAI, TAI} or (CAI in vi_sao and GO.search(lenh)):
        return False
    return not _xoa_theo_bien(lenh)


def _xoa_theo_bien(lenh: str) -> bool:
    """Xóa theo biến thì không biết nó trỏ đâu: để trưởng nhóm đọc."""
    return any(XOA.search(x) and "$" in TEP_TAM.sub("", x) for x in re.split(r"[;\n]+|&&", lenh))


def _bo_don_tam(lenh: str) -> str:
    """Bỏ câu xóa tệp, thư mục tạm do chính lệnh này đặt tên trong TEMP; biến gán lại hay đường dẫn lạ thì giữ nguyên để khóa."""
    if re.search(r"\$\{?env:TE?MP\}?\s*=|\b(?:Set-Variable|sv|Set-Item)\b", lenh, re.I):
        return lenh
    for ten, gia_tri in re.findall(r"""^[ \t]*(\w+)=["']?([^"'$`\s;&|()*?]+)["']?[ \t]*(?=[;\n]|$)""", lenh, re.M):  # bash: BASE="C:/.../Temp/kt38"
        if len(re.findall(rf"\b{ten}\+?=|\b(?:read|for|unset)\b[^;\n]*\b{ten}\b", lenh)) == 1:
            lenh = re.sub(rf"\$(?:{ten}\b|\{{{ten}\}})", lambda _: gia_tri, lenh)
    lenh = XOA_TAM.sub("", lenh)
    tam = r"[\\/]+".join(re.escape(x) for x in re.split(r"[\\/]+", tempfile.gettempdir()))
    lenh = re.sub(tam + r"[\\/]+(?=[\w-][\w.\-]*(?![\w.\-*?\\/]))", lambda m: "$env:TEMP\\", lenh, flags=re.I)
    for ten in re.findall(r"^[ \t]*(\w+)\s*=\s*(?:Path\()?tempfile\.mkdtemp\([^()\n]*\)\)?[ \t]*$", lenh, re.M):  # Python
        gan = rf"(?:^|;)[^()\n=;]*\b{ten}\b[^()\n=;]*=(?!=)|\([^()\n=]*\b{ten}\b[^()\n=]*\)\s*=(?!=)|\b{ten}\s*(?:[+\-*/|:]?=(?!=)|in\b)|\bas\s+{ten}\b"
        if len(re.findall(gan, lenh, re.M)) == 1:
            lenh = re.sub(rf"\bshutil\.rmtree\(\s*{ten}\s*(?:,\s*ignore_errors\s*=\s*True\s*)?\)", "", lenh)
    for ten in re.findall(r"""\$(\w+)\s*=\s*Join-Path\s+\$env:TE?MP\s+\(?\s*["'][\w-][\w.-]*["'](?:\s*\+\s*\[guid\]::NewGuid\(\)(?:\.ToString\(\s*(?:'\w')?\s*\))?)?\s*\)?[ \t]*(?=[\r\n;])""", lenh, re.I):
        if len(re.findall(rf"\${ten}\b\s*(?:[+\-*/]?=|in\b)", lenh, re.I)) == 1:
            lenh = re.sub(rf"\bRemove-Item\b(?:\s+-(?:Recurse|Force|LiteralPath|Path))*\s+\${ten}(?:\s+-(?:Recurse|Force|ErrorAction\s+\w+))*[ \t]*(?=[\r\n;}}]|$)", "", lenh, flags=re.I)
    return lenh


def _xet_bo_cai(lenh: str, thu_muc: str) -> tuple[str, bool]:
    """(lệnh đã bỏ msiexec chạy bộ cài của dự án, có chạy bộ cài nằm ngoài dự án không)"""
    du_an = re.split(r"[\\/]\.van-phong-ai[\\/]", thu_muc)[0]
    la = False

    def xet(m):
        nonlocal la
        tep = m["tep"].strip("\"'")
        if not TEN_BO_CAI.search(tep):
            return m[0]
        may = re.sub(r"^/([a-z])/", r"\1:/", tep, flags=re.I)
        if re.search(r"^[\\/]|^\w{2,}:|[$%~]", may) or not trong(os.path.join(thu_muc, may), du_an):
            la = True
            return m[0]
        return re.sub(r"\bmsiexec(?:\.exe)?\b", "bo_cai", m[0], flags=re.I)
    return BO_CAI.sub(xet, lenh), la


def _tu(cau: str) -> list[str]:
    """Tách câu lệnh thành từng từ; chữ có > < $ ` nằm ngoài nháy thì câu không còn là câu đơn giản, trả về rỗng."""
    tu = re.findall(r"""\"[^\"]*\"|'[^']*'|[^\s\"']+""", re.sub(r"\s2>&1\s*$", "", cau.strip()))
    return [] if any(re.search(r"[$`]", x) or x[0] not in "\"'" and re.search(r"[<>(){}&]", x) for x in tu) else [x.strip("\"'") for x in tu]


def _goi(cau: str, req: str | None = None) -> set[tuple[str, str]]:
    """Các gói một câu lệnh cài từ kho chính thức; rỗng nếu câu đó không phải lệnh cài đơn giản. req: nội dung requirements.txt."""
    for kho, (lenh, goi, co, co_them) in KHO_CAI.items():
        m = re.match(lenh + r"(?=\s)", cau.strip(), re.I)
        if not m:
            continue
        tu, ds = iter(_tu(cau.strip()[m.end():])), set()
        for x in tu:
            if x in ("-g", "--global"):
                kho = "npm -g"
            if re.fullmatch(co, x):
                continue
            if x in co_them:
                if not re.fullmatch(co_them[x], next(tu, "")):
                    return set()
            elif kho == "pip" and x == "-r" and req and next(tu, "") == "requirements.txt":
                dong = [d for d in (y.split("#")[0].strip().replace(" ", "") for y in req.splitlines()) if d]
                if not all(re.fullmatch(goi, d) for d in dong):
                    return set()
                ds |= {(kho, d.lower()) for d in dong}
            elif re.fullmatch(goi, x):
                ds.add((kho, x.lower()))
            else:
                return set()
        return ds
    return set()


def _la_tai_tep(cau: str) -> bool:
    """Câu lệnh chỉ tải ảnh, nhạc, font... vào trong thư mục đang đứng: mọi cờ đều quen, mỗi địa chỉ có một tệp đích."""
    ds = _tu(cau)
    for ten, mot_minh, kem, dich in CO_TAI.values():
        if not ds or not re.fullmatch(ten, ds[0]):
            continue
        tu, so_url, so_dich = iter(ds[1:]), 0, 0
        for x in tu:
            if re.fullmatch(r"https?://[^\s%]+(?:%[0-9A-Fa-f]{2}[^\s%]*)*", x):
                so_url += 1
            elif re.fullmatch(dich, x):
                d = next(tu, "")
                if not DUOI_TAI.search(d) or re.search(r"^[\\/~]|[:%*?]|(?:^|[\\/])\.(?![\\/])", d):
                    return False
                so_dich += 1
            elif re.fullmatch(kem, x):
                next(tu, "")
            elif not re.fullmatch(mot_minh, x):
                return False
        return so_url == so_dich > 0
    return False


def _than(lenh: str, thu_muc: str) -> tuple[str, str]:
    """(dòng xin mạng của Codex, phần lệnh đã bỏ vỏ và đường dẫn dự án)"""
    mang = MANG_CODEX.match(lenh)
    than = lenh[mang.end():] if mang else lenh
    vo = VO.match(than)
    return mang.group(0) if mang else "", _bo_thu_muc(vo.group(2) if vo else than, thu_muc)


def goi_cai(lenh: str, thu_muc: str) -> set[tuple[str, str]]:
    """Các gói lệnh này cài từ kho chính thức; rỗng nếu lệnh còn làm việc khác ngoài cài và xem."""
    mang, than = _than(lenh, thu_muc)
    if mang and MANG_CODEX.match(mang).group(1) not in KHO_THU_VIEN or Path(thu_muc, ".npmrc").exists():
        return set()
    kq = set()
    for x in filter(None, map(str.strip, re.split(r"&&|[;\n|]", than))):
        goi = _goi(x)
        if not goi and (XEM_CAM.search(x) or not XEM.fullmatch(x)):
            return set()
        kq |= goi
    return kq


def _bo_cai_tai(lenh: str, thu_muc: str, cwd: str, tep: list[tuple[str, str]]) -> str:
    """Bỏ các câu cài từ kho chính thức và câu chỉ tải ảnh, nhạc, font về dự án: Trợ lý được xét. Phần còn lại vẫn bị soi như cũ."""
    mang, than = _than(lenh, thu_muc)
    if DOI_KHO.search(than) or Path(thu_muc, ".npmrc").exists():
        return lenh
    trong_du_an = (not cwd or trong(os.path.join(thu_muc, cwd), thu_muc)) and not NGOAI.search(re.sub(r"https?://\S+", "", than))
    req, tai = dict(tep).get("requirements.txt"), False
    doan = re.split(r"(&&|[;\n|])", than)
    for i in range(0, len(doan), 2):
        la_tai = trong_du_an and _la_tai_tep(doan[i])
        if la_tai or _goi(doan[i], req):
            doan[i], tai = "da_xet", tai or la_tai
    if "da_xet" not in doan:
        return lenh
    return ("" if tai else mang) + "".join(doan)


def khoa_cung(lenh: str, thu_muc: str, cwd: str, tep: list[tuple[str, str]]) -> str:
    """Vì sao Trợ lý không được duyệt thay lệnh này; "" là được. tep: script lệnh gọi thẳng (tep_lien_quan)."""
    lenh = _bo_cai_tai(_bo_don_tam(lenh), thu_muc, cwd, tep)
    for x in xet_het(lenh, thu_muc, cwd)[1]:
        if x == GHI_NGOAI and not HE_THONG.search(CHAY_EXE.sub("", DAT_NHE.sub("", lenh))):
            continue
        if x == DOI_MAY and not dict(NHAY_CAM)[DOI_MAY].search(XEM_MAY.sub("", DAT_NHE.sub("", TAT_CT.sub("", lenh)))):
            continue  # chỉ tắt chương trình đang chạy hay đổi cài đặt nhẹ: để Trợ lý đọc
        return x
    if _xoa_theo_bien(lenh):
        return "xóa tệp mà không rõ ở đâu"
    for ten, nd in tep:
        ly_do = next((x for x, mau in NHAY_CAM if x in (TIEN, CAI, GUI) and mau.search(nd)), "") or (TAI if TAI_SCRIPT.search(nd) else "")
        if ly_do:
            return f"{ten} có đoạn {ly_do}"
    return ""


def xet_het(lenh: str, thu_muc: str, cwd: str = "") -> tuple[str, list[str]]:
    vi_sao = []
    ngoai_san = bool(cwd) and not trong(cwd if os.path.isabs(cwd) else os.path.join(thu_muc, cwd), thu_muc)
    mang = MANG_CODEX.match(lenh)
    if mang:
        if mang.group(1) not in KHO_THU_VIEN:
            vi_sao.append(TAI)
        lenh = lenh[mang.end():]
    vo = VO.match(lenh)
    chu = _bo_thu_muc(vo.group(2) if vo else lenh, thu_muc).strip()
    chu = BO_BIEN.sub("bo_bien", chu)
    if not chu:
        return "nhay_cam", ["không rõ lệnh làm gì"]
    chu, bo_cai_la = _xet_bo_cai(chu, thu_muc)
    if bo_cai_la:
        vi_sao.append(CAI)
    for ly_do, mau in NHAY_CAM:
        if mau.search(XEM_MAY.sub("xem_may", chu) if ly_do == DOI_MAY else chu):
            vi_sao.append(ly_do)
    khong_tam = TEP_TAM.sub("tep_tam", chu)
    if not XOA.search(chu):  # ghi, đọc tệp tạm thì được; lệnh có xóa thì vẫn xét kỹ
        khong_tam = TAM_THAT.sub("tep_tam", khong_tam)
    ngoai = ngoai_san or bool(NGOAI.search(khong_tam))
    if ngoai:
        if RIENG_TU.search(khong_tam):
            vi_sao.append("đọc chỗ có thể chứa tệp riêng của bạn")
        # từng câu lệnh (giữ nguyên ống dẫn): câu chỉ đụng tệp tạm thì bỏ qua, câu có biến thì không rõ nó trỏ đâu nên vẫn hỏi
        for x in re.split(r"[;\n]+|&&", khong_tam):
            ro_rang = re.fullmatch(r"\s*(?:Remove-Item|rm|del|ri)(?:\s+-(?:Force|ErrorAction\s+\w+))*(?:\s+-(?:Literal)?Path)?((?:\s*,?\s*[\"']?tep_tam[\"']?)+)(?:\s+-(?:Force|ErrorAction\s+\w+))*\s*", x, re.I)
            if XOA.search(x) and not ro_rang:
                vi_sao.append("xóa tệp trong khi có đụng tới chỗ ngoài thư mục của việc")
            if GHI.search(re.sub(r"\d?>&\d|\d?>\s*(?:\$null|nul|/dev/null)\b|\d?>>?\s*([\"']?)tep_tam\1(?=\s|$)", "", x, flags=re.I)) and (ngoai_san or NGOAI.search(x)):
                vi_sao.append(GHI_NGOAI)
    doan = [x.strip() for x in re.split(r"[;\n&|]+", chu) if x.strip()]
    for x in doan:
        if PIP.search(x) and not VENV.search(x):
            vi_sao.append(CAI)
        if TAI_WEB.search(x) and not (HOST.findall(x) and set(HOST.findall(x)) <= {"localhost", "127.0.0.1"}):
            vi_sao.append("gửi dữ liệu lên mạng" if GUI_WEB.search(x) else TAI)
    if vi_sao:
        return "nhay_cam", vi_sao
    if not mang and not ngoai and not XOA.search(chu) and not XEM_CAM.search(chu) and all(XEM.fullmatch(x) for x in doan):
        return "xem", []
    return "thuong", []


def tep_lien_quan(lenh: str, thu_muc: str) -> list[tuple[str, str]]:
    """[(tên, nội dung)] các script lệnh sẽ chạy và tệp khai báo thư viện, để người duyệt đọc đúng thứ sắp chạy."""
    ten = [m.group(0) for m in TEP_CHAY.finditer(_bo_thu_muc(lenh, thu_muc))]
    if re.search(r"\b(?:install|sync|add|ci)\b", lenh):
        ten += KE_KHAI
    # script ở ngoài (tệp tạm, việc khác) cũng phải được đọc trước khi duyệt
    mo_rong = re.sub(r"\$\{?env:TE?MP\}?|%TE?MP%", lambda _: tempfile.gettempdir(), lenh, flags=re.I)
    ten += [x for x in TEP_NGOAI.findall(mo_rong) if not trong(x, thu_muc)]
    kq = {}
    for x in ten:
        p = Path(thu_muc, x)
        if x not in kq and p.is_file():
            kq[x] = p.read_text("utf-8", errors="replace")
    return list(kq.items())
