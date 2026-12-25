"""Trình duyệt riêng của app: Edge (không có thì Chrome, rồi tới trình duyệt nhân Chromium khác) với hồ sơ riêng trong du-lieu/chrome, không đụng trình duyệt người dùng đang dùng. Trong code gọi chung là Chrome vì Edge cùng lõi.

Các AI điều khiển nó qua chrome-devtools-mcp của Google (mcp_chrome.py đứng giữa để app hỏi trước những lần bấm quan trọng).
Người dùng tự đăng nhập trong đó; app không đọc cookie hay mật khẩu. Tệp tải về nằm trong thư mục tai-ve-chrome của dự án.
"""

import ctypes
import json
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

from . import cai_dat
from .du_an import LoiDuAn
from .tien_ich import KHONG_HIEN_CUA_SO, TREN_WINDOWS, doc_json
from .tim_lenh import ThieuPhanMem, co_chuong_trinh

TEN_MCP = "chrome_rieng"
TAI_VE = "tai-ve-chrome"
BAN_CONG_CU = "1.17.0"
TRANG_DAU = "https://flow.google.com/"
CHI_DOC = ("list_pages", "select_page", "take_snapshot", "take_screenshot", "wait_for")
CONG_CU = (*CHI_DOC, "new_page", "navigate_page", "close_page", "click", "fill", "fill_form", "press_key", "type_text", "hover", "drag",
           "upload_file", "handle_dialog", "lam_loat")
# shortcut: nhận ra nút tốn credit, gửi, mua, xóa bằng chữ trên nút; trang dùng chữ khác thì thêm vào đây
NUT_HOI = re.compile(r"tạo|create|generat|animate|extend|upscale|mở rộng|submit|gửi|send|arrow_(?:forward|upward)|retry|thử lại|"
                     r"mua|buy|purchase|pay|thanh toán|checkout|order|đặt hàng|subscribe|upgrade|nâng cấp|đăng|publish|post|share|chia sẻ|"
                     r"delete|remove|xóa|xoá|confirm|xác nhận|allow|cho phép|accept|agree|đồng ý|sign ?in|log ?in|continue|tiếp tục", re.I)
PHIM_AN_TOAN = re.compile(r"(?:(?:Shift|Control)\+)*(?:Tab|Escape|Backspace|Delete|Home|End|PageUp|PageDown|Arrow(?:Up|Down|Left|Right)|[AaCcVvXxZz])")
KHOA = "có thể tốn credit, gửi dữ liệu ra ngoài hoặc đổi thứ trong tài khoản của bạn"


def _trinh_duyet_da_cai() -> list[Path]:
    """Các trình duyệt Windows đang biết, nhân nào cũng có."""
    if not TREN_WINDOWS:
        return []
    import winreg
    ds = []
    for goc in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(goc, r"SOFTWARE\Clients\StartMenuInternet") as k:
                for ten in [winreg.EnumKey(k, i) for i in range(winreg.QueryInfoKey(k)[0])]:
                    try:
                        ds.append(Path(winreg.QueryValue(k, ten + r"\shell\open\command").strip(' "')))
                    except OSError:  # mục gỡ dở, không có lệnh mở
                        pass
        except OSError:
            pass
    return ds


def tim_trinh_duyet() -> str:
    """Edge trước: người dùng hay dùng Chrome, khác chương trình thì khỏi lẫn cửa sổ và biểu tượng. Không có cả hai thì lấy trình duyệt nhân Chromium bất kỳ."""
    for ten in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
        for goc in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            f = Path(os.environ.get(goc, "")) / ten
            if f.is_file():
                return str(f)
    for f in _trinh_duyet_da_cai():
        if f.is_file() and any(f.parent.glob("*/v8_context_snapshot.bin")):  # tệp chỉ nhân Chromium có
            return str(f)
    raise ThieuPhanMem("trinh_duyet")


def can_hoi(ten: str, ts: dict, nhan: str) -> dict | None:
    """None: làm luôn. Không thì phần nội dung của thẻ hỏi người dùng. nhan: chữ của nút sắp bấm, theo lần chụp trang gần nhất."""
    if ten in ("new_page", "navigate_page"):
        url = str(ts.get("url") or "")
        if not url and ten == "navigate_page" or url == "about:blank":
            return None
        may = urlsplit(url).hostname if url.startswith(("https://", "http://")) else ""
        if not may:
            raise LoiDuAn("Chỉ mở được trang web có địa chỉ http hoặc https.")
        return {"ngan": f"mở trang {may} trong trình duyệt riêng", "chi_tiet": url[:2000], "tu_duoc": True, "khoa_luon": f"chrome:{may}",
                "nhan_luon": "Luôn cho phép trang này"}
    if ten == "click" and (not nhan or NUT_HOI.search(nhan)):
        chu = re.sub(r"^[a-z0-9]+(?:_[a-z0-9]+)+(?=[^\W\d_a-z])", "", nhan)  # bỏ tên biểu tượng dính trước chữ: arrow_forwardCreate
        viec = f"bấm nút “{chu}”" if nhan else "bấm một nút không có chữ"
    elif ten == "press_key" and not PHIM_AN_TOAN.fullmatch(str(ts.get("key") or "")):
        viec = f"nhấn phím {ts.get('key')}"
    elif ten == "type_text" and (ts.get("submitKey") or re.search(r"[\r\n]", str(ts.get("text") or ""))):
        viec = "gõ chữ rồi nhấn Enter"
    elif ten == "handle_dialog" and ts.get("action") != "dismiss":
        viec = "đồng ý hộp hỏi của trang"
    elif ten == "upload_file":
        viec = "tải tệp của bạn lên trang"
    else:
        return None
    return {"ngan": f"{viec} trong trình duyệt riêng", "chi_tiet": "", "tu_duoc": False, "khoa": KHOA}


def ten_chua_co(thu_muc: Path, ten: str) -> Path:
    """Chrome bị điều khiển thì ghi đè tệp trùng tên: tự thêm (2), (3)…"""
    goc = Path(re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", ten).strip(". ") or "tep")
    f, i = thu_muc / goc.name, 2
    while f.exists():
        f, i = thu_muc / f"{goc.stem} ({i}){goc.suffix}", i + 1
    return f


if TREN_WINDOWS:
    from ctypes import wintypes

    _u32 = ctypes.WinDLL("user32")
    _LIET_KE = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    _u32.EnumWindows.argtypes = [_LIET_KE, wintypes.LPARAM]
    _u32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _u32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    _u32.ShowWindow.argtypes = _u32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    _u32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
    _u32.GetForegroundWindow.restype = wintypes.HWND
    _u32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, *[ctypes.c_int] * 4, wintypes.UINT]
    for _h in (_u32.GetWindowTextLengthW, _u32.IsIconic, _u32.IsWindowVisible, _u32.SetForegroundWindow):
        _h.argtypes = [wintypes.HWND]
SW_AN, SW_HIEN_KHONG_CHIEM, SW_HIEN_YEN = 0, 4, 8
KIEU_MO_RONG, CUA_SO_PHU = -20, 0x80  # GWL_EXSTYLE, WS_EX_TOOLWINDOW: không có trên thanh tác vụ và Alt+Tab
RA_NGOAI = 20000  # đẩy cửa sổ sang trái chừng này điểm ảnh là khuất hẳn
CHI_DOI_CHO, CHI_NOI_LEN = 0x15, 0x13  # SWP_NOACTIVATE | SWP_NOSIZE, cộng SWP_NOZORDER hoặc SWP_NOMOVE


def cua_so(pid: int) -> list:
    """Các cửa sổ trình duyệt của tiến trình Chrome này, kể cả đang ẩn."""
    ra = []
    if not TREN_WINDOWS:
        return ra

    def xem(h, _):
        cua, lop = wintypes.DWORD(), ctypes.create_unicode_buffer(32)
        _u32.GetWindowThreadProcessId(h, ctypes.byref(cua))
        if cua.value == pid:
            _u32.GetClassNameW(h, lop, 32)
            if lop.value == "Chrome_WidgetWin_1" and _u32.GetWindowTextLengthW(h):
                ra.append(h)
        return True
    _u32.EnumWindows(_LIET_KE(xem), 0)
    return ra


def doi_cho(h, an: bool):
    """Đưa cửa sổ ra ngoài màn hình hoặc về chỗ cũ. Không dùng SW_HIDE để ẩn: hiện rồi ẩn lại kiểu đó thì Chrome ngừng vẽ, AI chụp trang bị treo."""
    if _u32.IsIconic(h):
        _u32.ShowWindow(h, SW_AN)  # không ẩn trước thì lúc phục hồi Chrome giành bàn phím của người dùng
        _u32.ShowWindow(h, SW_HIEN_KHONG_CHIEM)
    o = wintypes.RECT()
    _u32.GetWindowRect(h, ctypes.byref(o))
    kieu = _u32.GetWindowLongW(h, KIEU_MO_RONG)
    if an == (o.left < -RA_NGOAI // 2) == bool(kieu & CUA_SO_PHU) and _u32.IsWindowVisible(h):
        return
    _u32.ShowWindow(h, SW_AN)  # phải ẩn thì thanh tác vụ mới nhận kiểu mới
    _u32.SetWindowLongW(h, KIEU_MO_RONG, kieu | CUA_SO_PHU if an else kieu & ~CUA_SO_PHU)
    if an != (o.left < -RA_NGOAI // 2):
        _u32.SetWindowPos(h, None, o.left + (-RA_NGOAI if an else RA_NGOAI), o.top, 0, 0, CHI_DOI_CHO)
    _u32.ShowWindow(h, SW_HIEN_YEN)


class ChromeRieng:
    """Cả app dùng chung một Chrome. Mỗi lúc một dự án, vì tệp tải về vào thư mục của dự án đang dùng."""

    def __init__(self):
        self.khoa = threading.RLock()
        self.phong = None  # VanPhong đang dùng
        self.hien = False  # người dùng đang cho hiện cửa sổ; bình thường chạy ẩn
        self._ws = None
        self._pid = 0
        self.luc_tab = 0.0  # lần cuối có tab, cửa sổ mới hay AI chọn tab
        self._ma = 0
        self._tai_ve = Path()

    @property
    def goc(self) -> Path:
        return cai_dat.THU_MUC_DU_LIEU / "chrome"

    @property
    def ho_so(self) -> Path:
        return self.goc / "ho-so"

    # ---------- bộ công cụ ----------
    def tep_cong_cu(self) -> Path | None:
        g = self.goc / "cong-cu" / "node_modules" / "chrome-devtools-mcp"
        tt = doc_json(g / "package.json", {}) or {}
        f = g / str((tt.get("bin") or {}).get("chrome-devtools-mcp") or "")
        return f if tt.get("version") == BAN_CONG_CU and f.is_file() else None

    def cai(self):
        """Tải chrome-devtools-mcp của Google từ npm (một lần, khoảng 11 MB). Chỉ gọi khi người dùng bật công tắc."""
        with self.khoa:
            tim_trinh_duyet()
            if not co_chuong_trinh("node") or not co_chuong_trinh("npm"):
                raise ThieuPhanMem("node")
            if self.tep_cong_cu():
                return
            npm = shutil.which("npm")
            tm = self.goc / "cong-cu"
            tm.mkdir(parents=True, exist_ok=True)
            (tm / "package.json").write_text('{"private": true}', "utf-8")
            try:
                kq = subprocess.run([npm, "install", "--ignore-scripts", "--no-audit", "--no-fund", f"chrome-devtools-mcp@{BAN_CONG_CU}"], cwd=tm,
                                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, stdin=subprocess.DEVNULL,
                                    creationflags=KHONG_HIEN_CUA_SO)
            except (OSError, subprocess.TimeoutExpired) as e:
                raise LoiDuAn(f"Chưa tải được bộ công cụ trình duyệt: {e}")
            if not self.tep_cong_cu():
                raise LoiDuAn(f"Chưa tải được bộ công cụ trình duyệt: {(kq.stderr or kq.stdout).strip()[-300:]}")

    def mcp(self, python: str, env: dict, cwd: str, du_an: str) -> dict | None:
        """Cấu hình máy chủ MCP cho một AI; None khi chưa có bộ công cụ."""
        f = self.tep_cong_cu()
        node = shutil.which("node")
        if not f or not node:
            return None
        co = ["--autoConnect", f"--userDataDir={self.ho_so}", "--no-usage-statistics", "--no-performance-crux", "--no-category-performance",
              "--no-category-emulation", "--no-category-network", "--no-category-memory", "--no-javascript-evaluation", "--no-file-navigations",
              "--no-devtools-comments", "--no-source-maps", f"--filesystemRoot={cwd}", f"--filesystemRoot={Path(du_an) / TAI_VE}"]
        return {"command": python, "args": [str(Path(__file__).with_name("mcp_chrome.py")), node, str(f), *co],
                "env": {**env, "VP_CONG_CU": ",".join(CONG_CU)}}

    # ---------- mở, đóng ----------
    def _lenh(self, *them) -> list[str]:
        chon = self.ho_so / "Default" / "Preferences"
        if not chon.exists():  # hồ sơ mới: tắt ô hỏi dịch trang, vì ô đó bật lên giữa màn hình dù cửa sổ đang khuất
            chon.parent.mkdir(parents=True, exist_ok=True)
            chon.write_text('{"translate": {"enabled": false}}', "utf-8")
        return [tim_trinh_duyet(), f"--user-data-dir={self.ho_so}", "--no-first-run", "--no-default-browser-check", "--disable-background-mode",
                "--hide-crash-restore-bubble",
                # CalculateNativeWinOcclusion: bị cửa sổ khác che vẫn vẽ trang. msImplicitSignin: Edge tự đăng nhập tài khoản Microsoft của Windows vào hồ sơ này
                "--disable-features=CalculateNativeWinOcclusion,msImplicitSignin", "--window-position=40,40", *them]  # Chrome nhớ chỗ khuất lần trước, không chỉ rõ thì cửa sổ đăng nhập mở ngoài màn hình

    def dang_nhap(self):
        """Mở như Chrome thường, không có cổng điều khiển, để người dùng tự đăng nhập."""
        with self.khoa:
            if self.phong and self.phong.dang_dung_chrome():
                raise LoiDuAn("AI đang dùng trình duyệt riêng. Đợi xong việc hoặc bấm Dừng rồi mở lại.")
            self.dong()
            self.ho_so.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(self._lenh(TRANG_DAU))

    def san_sang(self, phong, tai_ve: Path):
        """Chrome đang mở, điều khiển được, và tải tệp về đúng dự án này."""
        with self.khoa:
            if self.phong is not phong and self.phong and self.phong.dang_dung_chrome():
                raise LoiDuAn("Trình duyệt riêng đang được một dự án khác dùng. Làm phần khác trước, hoặc báo lại là phải đợi.")
            tai_ve.mkdir(parents=True, exist_ok=True)
            moi, dang_hien = not self._ws, self.hien
            if moi:
                self._ws = self._noi() or self._mo()
                self._pid, self.hien = next((p["id"] for p in self._hoi(self._ws, "SystemInfo.getProcessInfo").get("processInfo") or [] if p["type"] == "browser"), 0), False
                het = time.monotonic() + 3
                while not os.environ.get("VP_CHROME_AN") and not cua_so(self._pid) and time.monotonic() < het:
                    time.sleep(0.02)
                threading.Thread(target=self._nghe, args=(self._ws,), daemon=True).start()
                self._gui("Target.setDiscoverTargets", discover=True)
                if TREN_WINDOWS:
                    threading.Thread(target=self._giu_ban_phim, args=(self._ws,), daemon=True).start()
            if moi or self._tai_ve != tai_ve:  # đặt tên tệp theo mã rồi tự đổi tên, để không ghi đè tệp trùng tên
                self._gui("Browser.setDownloadBehavior", behavior="allowAndName", downloadPath=str(tai_ve), eventsEnabled=True)
            self.phong, self._tai_ve = phong, tai_ve
            if not self.hien or any(_u32.IsIconic(h) for h in cua_so(self._pid)):  # thu nhỏ thì Chrome ngừng vẽ, AI chụp trang bị treo: coi như ẩn
                self._an()
        if moi or dang_hien != self.hien:
            phong.phat_phan("doi")

    def _cua_so_moi(self, url: str) -> dict:
        """Mỗi trang một cửa sổ, mở ở chế độ nền: để Chrome tự mở thì nó giành bàn phím của người dùng, còn tab khuất sau tab khác thì chụp bị treo."""
        return {"url": url, "newWindow": True, "background": True, "left": 40 - (0 if self.hien else RA_NGOAI), "top": 40}

    def mo_tab(self, dau: str):
        """Mở trang trống cho AI, địa chỉ có `dau` để nhận ra."""
        with self.khoa:
            self._gui("Target.createTarget", **self._cua_so_moi(f"about:blank#{dau}"))

    # ---------- ẩn, hiện cửa sổ ----------
    def _an(self):
        self.hien = False
        for h in cua_so(self._pid):
            doi_cho(h, True)

    def xem(self, hien: bool):
        with self.khoa:
            if not self._ws:
                raise LoiDuAn("Trình duyệt riêng đang đóng. AI bắt đầu dùng thì mới xem được.")
            if not hien:
                return self._an()
            self.hien = True
            for h in reversed(cua_so(self._pid)):  # cửa sổ mới nhất nổi lên trên cùng
                doi_cho(h, False)
                for tren in (-1, -2):  # HWND_TOPMOST rồi NOTOPMOST: nổi lên trên mà không giành bàn phím, kẻo ẩn đi rồi người dùng vẫn gõ vào Chrome
                    _u32.SetWindowPos(h, tren, 0, 0, 0, 0, CHI_NOI_LEN)

    def _giu_ban_phim(self, ws):
        """Link tự mở tab mới hay cửa sổ con làm Chrome giành bàn phím: trả về cửa sổ người dùng đang dùng. Người dùng tự bấm vào Chrome đang hiện thì thôi."""
        truoc, luc_vao, con, pid = None, 0.0, 0, wintypes.DWORD()
        while self._ws is ws:
            time.sleep(0.03)
            h = _u32.GetForegroundWindow()
            _u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if not h or pid.value != self._pid:
                truoc, luc_vao, con = h or truoc, 0.0, 5
                if time.monotonic() - self.luc_tab < 1:  # cửa sổ con vừa mở; đẩy đi trước khi trả bàn phím thì Windows không cho trả
                    with self.khoa:
                        if not self.hien:
                            self._an()
                continue
            luc_vao = luc_vao or time.monotonic()
            if truoc and con and (not self.hien or abs(self.luc_tab - luc_vao) < 0.5):
                con -= 1  # Windows từ chối thì nó nháy thanh tác vụ, nên chỉ thử vài lượt
                _u32.mouse_event(0, 0, 0, 0, 0)  # tín hiệu chuột rỗng: người dùng đang gõ thì Windows chỉ cho chương trình vừa có tín hiệu nhập đổi cửa sổ (PowerToys cũng làm vậy)
                _u32.SetForegroundWindow(truoc)

    def trang_thai(self, phong) -> str:
        """Cho nút ở khung chat: "" (không có nút), "an" hay "hien"."""
        return "" if not self._ws or self.phong is not phong else "hien" if self.hien else "an"

    @staticmethod
    def _hoi(ws, lenh: str, **ts) -> dict:
        ws.send(json.dumps({"id": -1, "method": lenh, "params": ts}))
        while (tin := json.loads(ws.recv())).get("id") != -1:
            pass
        return tin.get("result") or {}

    def _noi(self):
        import websocket
        try:
            cong, duong = (self.ho_so / "DevToolsActivePort").read_text("utf-8").split()[:2]
            return websocket.create_connection(f"ws://127.0.0.1:{int(cong)}{duong}", timeout=5, suppress_origin=True)
        except (OSError, ValueError, websocket.WebSocketException):
            return None

    def _mo(self):
        self.ho_so.mkdir(parents=True, exist_ok=True)
        het = time.monotonic() + 2  # vừa đóng thì hồ sơ nhả chậm một chút
        while (self.ho_so / "lockfile").exists():  # còn mở mà không có cổng: cửa sổ đăng nhập, có khi từ lần chạy app trước
            if time.monotonic() > het:
                raise LoiDuAn("Người dùng đang mở trình duyệt riêng để đăng nhập. Báo họ đăng nhập xong thì đóng cửa sổ đó, rồi thử lại.")
            time.sleep(0.05)
        (self.ho_so / "DevToolsActivePort").unlink(missing_ok=True)
        an = ["--headless=new"] if os.environ.get("VP_CHROME_AN") else []  # bài thử chạy ẩn
        # bị cửa sổ khác che hay đang ẩn thì vẫn vẽ trang
        ve = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"]
        kieu = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=SW_AN) if TREN_WINDOWS else None
        subprocess.Popen(self._lenh("--remote-debugging-port=0", *ve, *an, "--no-startup-window"), startupinfo=kieu,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        het = time.monotonic() + 20
        while time.monotonic() < het:
            time.sleep(0.1)
            ws = self._noi()
            if ws:
                self._hoi(ws, "Target.createTarget", **self._cua_so_moi("about:blank"))
                return ws
        raise LoiDuAn("Không mở được trình duyệt riêng. Nếu cửa sổ của nó còn mở thì đóng lại rồi thử tiếp.")

    def _gui(self, lenh: str, **ts):
        self._ma += 1
        self._ws.send(json.dumps({"id": self._ma, "method": lenh, "params": ts}))

    def _nghe(self, ws):
        """Nghe tệp tải về cho tới khi Chrome đóng."""
        dang: dict[str, tuple] = {}
        ws.settimeout(None)
        try:
            while True:
                tin = json.loads(ws.recv())
                ts = tin.get("params") or {}
                if tin.get("method") == "Target.targetCreated" and ts["targetInfo"]["type"] == "page":
                    self.luc_tab = time.monotonic()
                elif tin.get("method") == "Browser.downloadWillBegin":
                    dang[ts["guid"]] = (self.phong, self._tai_ve, ts.get("suggestedFilename") or "")
                elif tin.get("method") == "Browser.downloadProgress" and ts.get("state") != "inProgress" and ts.get("guid") in dang:
                    phong, tm, ten = dang.pop(ts["guid"])
                    if ts["state"] == "completed":
                        try:
                            self._tai_xong(phong, tm, ts["guid"], ten)
                        except Exception:  # dự án vừa đóng: không báo được, vẫn nghe tiếp các tệp sau
                            pass
        except Exception:  # Chrome đã đóng: lần dùng sau mở lại
            pass
        with self.khoa:
            if self._ws is not ws:
                return
            self._ws, self.hien = None, False
        try:
            self.phong.phat_phan("doi")  # bỏ nút Xem Chrome
        except Exception:  # dự án vừa đóng
            pass

    @staticmethod
    def _tai_xong(phong, tm: Path, ma: str, ten: str):
        f = ten_chua_co(tm, ten)
        try:
            os.rename(tm / ma, f)
        except OSError as e:
            return phong.he_thong(f"Đã tải {ten} về nhưng chưa đổi được tên ({e}). Tệp đang ở {TAI_VE}/{ma}.")
        phong.he_thong(f"Trình duyệt riêng đã tải về {TAI_VE}/{f.name}.")

    def dong(self):
        """Đóng êm để Chrome kịp lưu đăng nhập, kể cả cửa sổ còn lại từ lần app tắt đột ngột."""
        with self.khoa:
            ws = self._ws or self._noi()
            if not ws:
                return
            try:
                ws.send('{"id": 0, "method": "Browser.close"}')
            except Exception:
                pass
        het = time.monotonic() + 8
        while (self.ho_so / "lockfile").exists() and time.monotonic() < het:  # Chrome giữ tệp này tới khi tắt hẳn
            time.sleep(0.05)


MAY = ChromeRieng()
