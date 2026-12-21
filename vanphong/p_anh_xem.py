"""Ảnh AI muốn người dùng xem bằng mắt: chép vào kho ảnh của dự án rồi hiện ngay trên thẻ, khỏi phải đi tìm thư mục."""

import hashlib
import re
from pathlib import Path

from .du_an import LoiDuAn

TOI_DA = 20
DUOI = ("png", "jpg", "jpeg", "webp", "gif")
_TEP = re.compile(r"[^\s`\"'()\[\]<>|*,;]+\.(?:%s)\b" % "|".join(DUOI), re.I)
_TRONG_NHAY = re.compile(r"`([^`\n]+)`")
_THU_MUC = re.compile(r"[A-Za-z]:[\\/][^\s`\"'()<>|*,;]+")
_NHAC_ANH = re.compile(r"ảnh|hình|xem|mẫu", re.I)


def _duoi_that(b: bytes) -> str:
    if b.startswith(b"\x89PNG\r\n"):
        return "png"
    if b.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    return "gif" if b.startswith((b"GIF87a", b"GIF89a")) else ""


def la_anh(ten: str) -> bool:
    return ten.lower().rsplit(".", 1)[-1] in DUOI


class PhanAnhXem:
    def _tep_anh(self, duong: str, goc: list[Path]) -> list[Path]:
        """Tệp ảnh, hoặc các ảnh nằm ngay trong thư mục. Chỉ nhận đường dẫn bên trong dự án."""
        du_an = Path(self.du_an["duong_dan"]).resolve()
        for g in goc:
            try:
                p = (g / duong).resolve()
                if not p.is_relative_to(du_an):
                    continue
                if p.is_file() and la_anh(p.name):
                    return [p]
                if p.is_dir() and p != du_an and (ds := sorted(x for x in p.iterdir() if x.is_file() and la_anh(x.name))):
                    return ds
            except (OSError, ValueError):
                continue
        return []

    def _goc_tim(self) -> list[Path]:
        viec = self.db.nhieu("SELECT thu_muc FROM viec WHERE thu_muc IS NOT NULL AND trang_thai NOT IN ('xong','huy') ORDER BY ma DESC")
        return [Path(v["thu_muc"]) for v in viec] + [Path(self.du_an["duong_dan"])]

    def _chep_anh(self, ds: list[Path]) -> list[dict]:
        kq = {}
        for p in ds:
            try:
                b = p.read_bytes() if p.stat().st_size <= 15_000_000 else b""
            except OSError:
                continue
            duoi = _duoi_that(b)
            if not duoi:
                continue
            tep = f"{hashlib.sha256(b).hexdigest()[:16]}.{duoi}"  # cùng nội dung thì cùng tên: không hiện một ảnh hai lần
            if not (self.thu_muc_anh() / tep).exists():
                self.thu_muc_anh().mkdir(parents=True, exist_ok=True)
                (self.thu_muc_anh() / tep).write_bytes(b)
            kq.setdefault(tep, {"tep": tep, "ten": p.stem})
            if len(kq) == TOI_DA:
                break
        return list(kq.values())

    def anh_cho_the(self, ds: list[str], chu: str = "") -> list[dict]:
        """ds: đường dẫn AI đưa (sai thì báo lại cho AI sửa). Không đưa thì dò trong chữ AI viết."""
        goc = self._goc_tim()
        tep, sai = [], []
        for x in ds:
            thay = self._tep_anh(x, goc)
            tep += thay
            if not thay:
                sai.append(x)
        if sai:
            raise LoiDuAn("Không thấy ảnh trong dự án: " + ", ".join(sai[:5]) + ". Ghi đường dẫn đầy đủ tới tệp png, jpg, webp, gif.")
        if not tep and _NHAC_ANH.search(chu):
            nhay = _TRONG_NHAY.findall(chu)
            thu_muc = [x.rstrip(".:") for x in nhay + _THU_MUC.findall(chu) if not la_anh(x)]
            ten = [x for x in nhay + _TEP.findall(chu) if la_anh(x)]
            noi = [p for x in thu_muc if re.match(r"[A-Za-z]:[\\/]", x) and (p := Path(x)).is_dir()]
            tep = [p for x in ten for p in self._tep_anh(x, noi + goc)]
            if not tep:  # chỉ nói thư mục, không nói tên ảnh
                tep = [p for x in thu_muc if re.search(r"[\\/]", x) for p in self._tep_anh(x, goc)]
        return self._chep_anh(tep)

    def the_anh_da_duyet(self, the: dict):
        """App hoặc Trợ lý vừa duyệt thay một thẻ có ảnh: ảnh vẫn chờ người dùng xem."""
        if the.get("anh"):
            ten = f"việc #{the['viec']} “{the['tieu_de']}”" if the["loai"] == "gop" else f"“{the.get('ngan') or the.get('tieu_de') or 'câu hỏi'}”"
            self.the_anh_moi(the.get("nguoi", ""), the["anh"], f"Đã duyệt thay bạn {ten}. Đây là ảnh để bạn xem lại.")

    def the_anh_moi(self, nguoi: str, anh: list[dict], ngan: str):
        """Thẻ chỉ để xem. Ảnh đang có trên thẻ khác thì thôi."""
        co = {a["tep"] for t in self.ds_the() for a in t.get("anh") or []}
        if any(a["tep"] not in co for a in anh):
            self.xoa_the_loai("xem_anh")  # bản mới thay bản cũ
            self.them_the("xem_anh", {"nguoi": nguoi, "ngan": ngan, "anh": anh})
