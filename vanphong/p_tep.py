"""Tệp đội làm ra: xem ảnh, video, nghe tiếng ngay trong chat và báo cáo; mở tệp, mở thư mục (người dùng yêu cầu 26/12/2026).

Chỉ nhận tệp nằm trong dự án, trừ .git và sổ sách của app. Loại không xem được trong app thì chỉ cho tải, không bao giờ chạy trong trang của app."""

import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

from .du_an import THU_MUC_DU_LIEU, LoiDuAn

KIEU = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif",
        "mp4": "video/mp4", "m4v": "video/mp4", "webm": "video/webm", "mov": "video/quicktime",
        "mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4", "ogg": "audio/ogg", "aac": "audio/aac", "flac": "audio/flac"}
LOAI = {"image": "anh", "video": "video", "audio": "tieng"}
# thứ người dùng nhận được, khác với mã nguồn
SAN_PHAM = {*KIEU, "pdf", "docx", "xlsx", "pptx", "zip"}
# mở bằng chương trình trên máy không chạy mã gì; loại khác chỉ mở thư mục chứa nó
MO_DUOC = {*SAN_PHAM, *"txt md csv json srt vtt doc xls ppt odt ods odp rtf html htm svg rar 7z psd".split()}
KHUC_XEM = 1024 * 1024      # một lần trả cho thẻ video: nhỏ để video đang dừng không chiếm kết nối của app
KHUC_TAI = 4 * 1024 * 1024  # một lần tải của điện thoại, qua máy trung gian
# [tên](đường dẫn), `đường dẫn`, hoặc đường dẫn viết trần không có dấu cách (chỉ thử từ đầu mỗi từ, chuỗi dài không làm treo app)
_NHAC = re.compile(r"\]\(([^)\n]+)\)|`([^`\n]+)`|(?<![^\s`\"'()\[\]<>|*,;])([^\s`\"'()\[\]<>|*,;]+\.(?:%s)\b)" % "|".join(KIEU), re.I)


def duoi(ten) -> str:
    return Path(ten).suffix[1:].lower()


class PhanTep:
    def tim_tep(self, duong) -> Path | None:
        """Tệp hay thư mục trong dự án theo đường dẫn AI viết. Thư mục riêng của việc đã dọn thì tìm ở dự án chính."""
        duong = str(duong or "").strip().strip("`\"'")
        if duong[:5].lower() == "file:":
            duong = unquote(re.sub(r"^file:/*", "", duong, flags=re.I))
        duong = re.sub(r"(?:#L\d+\S*|(?<=\w)(?::\d+)+)$", "", duong)  # tệp.py:12, tệp.py#L12
        if not duong or "://" in duong or duong[:2] in ("\\\\", "//", "\\/", "/\\") or not self.du_an:  # máy khác trong mạng: không đụng tới
            return None
        du_an = Path(self.du_an["duong_dan"]).resolve()
        for g in [du_an] if duong == "." else self._goc_tim():
            try:
                p = (g / duong).resolve()
                phan = p.relative_to(du_an).parts
                trong_viec = len(phan) > 3 and phan[0] == THU_MUC_DU_LIEU and phan[1] == "viec"
                if trong_viec and not p.exists():
                    p, trong_viec = du_an.joinpath(*phan[3:]), False
                    phan = phan[3:]
                if p.exists() and ".git" not in phan and (trong_viec or THU_MUC_DU_LIEU not in phan[:1]):
                    return p
            except (OSError, ValueError):
                continue
        return None

    def _tep_hoac_loi(self, duong) -> Path:
        p = self.tim_tep(duong)
        if not p:
            raise LoiDuAn("Không thấy tệp này trong dự án. Có thể AI đã xóa, đổi tên, hoặc để nó ngoài thư mục dự án.")
        return p

    def mo_ta_tep(self, p: Path) -> dict:
        thu_muc = p.is_dir()
        return {"duong": p.relative_to(Path(self.du_an["duong_dan"]).resolve()).as_posix(), "ten": p.name,
                "loai": "thu_muc" if thu_muc else LOAI.get(KIEU.get(duoi(p), "").split("/")[0], "tep"), "co": 0 if thu_muc else p.stat().st_size}

    def tep_de_xem(self, p: Path) -> dict:
        """Mô tả tệp để hiện trong chat, báo cáo. Ảnh thì giữ thêm một bản: tệp gốc đổi hay mất vẫn xem lại được."""
        x = self.mo_ta_tep(p)
        return {**x, "tep": a[0]["tep"]} if x["loai"] == "anh" and (a := self._chep_anh([p])) else x

    def tep_trong_chu(self, chu: str) -> list[dict]:
        """Ảnh, video, tiếng mà AI nhắc tới, tối đa 6."""
        kq = {}
        for link, nhay, tran in _NHAC.findall(chu):
            x = unquote(link) or nhay or tran
            if len(kq) < 6 and duoi(x) in KIEU and (p := self.tim_tep(x)) and p.is_file():
                m = self.tep_de_xem(p)
                if m["loai"] != "anh" or m.get("tep"):  # tệp giả ảnh thì thôi
                    kq.setdefault(m.get("tep") or m["duong"], m)
        return list(kq.values())

    # ---------- lệnh giao diện ----------
    def lenh_xem_tep(self, d):
        p = self._tep_hoac_loi(d.get("duong"))
        kq = {"tep": self.mo_ta_tep(p)}
        if p.is_dir():  # điện thoại không mở được thư mục của máy tính nên xem danh sách
            con = sorted((x for x in p.iterdir() if x.name not in (".git", THU_MUC_DU_LIEU)), key=lambda x: (x.is_file(), x.name.lower()))
            kq["con"] = [self.mo_ta_tep(x) for x in con[:300]]
        return kq

    def lenh_mo_tep(self, d):
        """Mở bằng chương trình trên máy tính đang chạy app."""
        p = self._tep_hoac_loi(d.get("duong"))
        chi_thu_muc = p.is_file() and (bool(d.get("thu_muc")) or duoi(p) not in MO_DUOC)
        if not chi_thu_muc:
            try:
                os.startfile(p)
                return None
            except OSError:  # máy chưa có chương trình mở loại này
                pass
        subprocess.Popen(f'explorer /select,"{p}"')
        return None if d.get("thu_muc") else {"chu": "Đã mở thư mục chứa tệp. Loại tệp này app không tự chạy, bạn bấm đúp vào nó nếu muốn mở."}
