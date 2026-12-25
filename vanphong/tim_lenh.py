"""Tìm chương trình claude / agy trên máy, kể cả khi PATH của cửa sổ đang mở bị cũ."""

import os
import re
import shutil
from pathlib import Path

from .du_an import LoiDuAn
from .tien_ich import TREN_WINDOWS, chay_lenh
from .tien_trinh import ENV_CLAUDE

TEN_LENH = {"claude": "claude", "antigravity": "agy", "codex": "codex", "deepseek": "claude"}
# mã: (tên, cần để làm gì, trang tải chính thức). App không tự cài, chỉ mở trang này khi người dùng bấm.
PHAN_MEM = {
    "git": ("Git", "App dùng Git để giữ từng phiên bản của dự án và cho mỗi việc một thư mục riêng, nên dự án nào cũng cần.",
            "https://git-scm.com/downloads/win"),
    "node": ("Node.js", "Cần để AI điều khiển trình duyệt riêng của app. Không dùng tính năng này thì không phải cài.", "https://nodejs.org/en/download"),
    "trinh_duyet": ("Microsoft Edge", "Cần cho trình duyệt riêng của AI. Cài Chrome hay trình duyệt nhân Chromium khác (Cốc Cốc, Brave…) cũng được. "
                    "Không dùng tính năng này thì không phải cài.", "https://www.microsoft.com/edge/download"),
    "claude": ("Claude Code", "Cần cho ai trong đội chạy bằng Claude hoặc DeepSeek. Không muốn cài thì đổi người đó sang AI khác trong ⚙.",
               "https://docs.claude.com/en/docs/claude-code/setup"),
    "antigravity": ("Antigravity", "Cần cho ai trong đội chạy bằng Antigravity. Không muốn cài thì đổi người đó sang AI khác trong ⚙.", "https://antigravity.google/download"),
    "codex": ("Codex", "Cần cho ai trong đội chạy bằng Codex. Không muốn cài thì đổi người đó sang AI khác trong ⚙.", "https://openai.com/codex/"),
}


class ThieuPhanMem(LoiDuAn, FileNotFoundError):
    """Máy chưa có phần mềm mà việc đang bấm cần. Giao diện hiện hộp hỏi cài, cài xong thì gửi lại đúng lệnh đó."""

    def __init__(self, ma: str):
        ten, de, _ = PHAN_MEM[ma]
        super().__init__(f"Máy chưa có {ten}. {de}")
        self.thieu = {"ma": ma, "ten": ten, "de": de}


def co_chuong_trinh(ten: str) -> bool:
    """Phần mềm cài trong lúc app đang mở thì PATH của app còn cũ: đọc lại từ Windows để mọi lệnh sau cũng thấy."""
    if not shutil.which(ten):
        moi = _path_moi_nhat()
        if not shutil.which(ten, path=moi):
            return False
        os.environ["PATH"] = moi
    return True


def lam_moi_path() -> str:
    """Nối thư mục của phần mềm vừa cài vào cuối PATH của app, để AI và lệnh test mở sau đó gọi được bằng tên."""
    co = os.environ.get("PATH", "").split(os.pathsep)
    gon = {os.path.normcase(x.rstrip("\\/")) for x in ("", *co)}
    for x in _path_moi_nhat().split(os.pathsep):
        if (g := os.path.normcase(x.rstrip("\\/"))) not in gon:
            gon.add(g)
            co.append(x)
            os.environ["PATH"] = os.pathsep.join(co)
    return os.environ.get("PATH", "")


def _path_moi_nhat() -> str:
    """Trên Windows đọc lại PATH từ registry (người dùng có thể vừa cài claude/agy)."""
    if not TREN_WINDOWS:
        return os.environ.get("PATH", "")
    try:
        import winreg
        phan = []
        for goc, khoa in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                          (winreg.HKEY_CURRENT_USER, r"Environment")):
            try:
                with winreg.OpenKey(goc, khoa) as k:
                    phan.append(os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]))
            except OSError:
                pass
        phan.append(os.environ.get("PATH", ""))
        return ";".join(phan)
    except Exception:
        return os.environ.get("PATH", "")


def _cho_hay_gap(ten: str) -> list[Path]:
    home = Path.home()
    la = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
    ad = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
    if ten == "claude":
        return [home / ".local" / "bin" / "claude.exe", home / ".local" / "bin" / "claude", ad / "npm" / "claude.cmd"]
    if ten == "agy":
        return [la / "agy" / "bin" / "agy.exe", home / ".local" / "bin" / "agy"]
    return []


def _codex_kem_app() -> str | None:
    """CLI nằm trong app Codex (Microsoft Store). Thư mục đổi theo phiên bản nên tra registry, lấy bản mới nhất."""
    if not TREN_WINDOWS:
        return None
    import winreg
    goc = r"Software\Classes\Local Settings\Software\Microsoft\Windows\CurrentVersion\AppModel\Repository\Packages"
    ds = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, goc) as k:
            for i in range(winreg.QueryInfoKey(k)[0]):
                ten = winreg.EnumKey(k, i)
                if ten.startswith("OpenAI.Codex_"):
                    with winreg.OpenKey(k, ten) as g:
                        f = Path(winreg.QueryValueEx(g, "PackageRootFolder")[0]) / "app" / "resources" / "codex.exe"
                    if f.exists():
                        ds.append(([int(x) for x in ten.split("_")[1].split(".")], str(f)))
    except (OSError, ValueError):
        pass
    return max(ds)[1] if ds else None


def tim(ten: str) -> str | None:
    if ten == "codex" and (kem := _codex_kem_app()):
        return kem
    duong = shutil.which(ten, path=_path_moi_nhat())
    if duong:
        return duong
    for p in _cho_hay_gap(ten):
        if p.exists():
            return str(p)
    return None


def lenh_cho_ai(ai: str, cau_hinh: dict | None = None) -> list[str]:
    """Lệnh để chạy AI. `cau_hinh` (cài đặt "lenh_ai") cho phép chỉ định đường dẫn riêng (dùng khi thử)."""
    rieng = (cau_hinh or {}).get(ai) or (ai == "deepseek" and (cau_hinh or {}).get("claude"))  # DeepSeek chạy bằng Claude Code
    if rieng:
        return list(rieng)
    duong = tim(TEN_LENH[ai])
    if not duong:
        raise ThieuPhanMem("claude" if ai == "deepseek" else ai)
    return [duong]


def phien_ban(ai: str, cau_hinh: dict | None = None) -> str:
    try:
        lenh = lenh_cho_ai(ai, cau_hinh)
    except FileNotFoundError:
        return ""
    ma, ra = chay_lenh(lenh + ["--version"], thoi_gian=20)
    return ra.strip().splitlines()[0][:80] if ma == 0 and ra.strip() else ""


def cap_nhat(ai: str, cau_hinh: dict | None = None) -> str:
    """Chạy lệnh cập nhật chính thức của CLI, trả về một dòng kết quả. Đã thử thật 19/12/2026 với claude và agy."""
    cu = phien_ban(ai, cau_hinh)
    if not cu:
        return "chưa cài."
    ma, ra = chay_lenh(lenh_cho_ai(ai, cau_hinh) + ["update"], thoi_gian=600, env_them=ENV_CLAUDE if ai == "claude" else None)
    moi = phien_ban(ai, cau_hinh)
    if not moi:
        return "cập nhật xong nhưng không chạy được. Hãy cài lại từ trang chính thức."
    if moi != cu:
        return f"{cu} → {moi}"
    if ma != 0:
        return f"chưa cập nhật được, vẫn dùng bản {cu}. Kiểm tra mạng rồi thử lại."
    if re.search(r"up to date|already on the latest", ra, re.I):
        return f"đã mới nhất ({cu})."
    return f"vẫn là {cu}. CLI báo: {(ra.strip().splitlines() or ['không nói gì'])[-1][:200]}"
