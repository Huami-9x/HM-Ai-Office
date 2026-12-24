"""Mục đích dự án, các AI được dùng, gợi ý đội theo ngành nghề (mục 3)."""

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from . import deepseek, du_an, goi_y_ai, kien_thuc, loi_dan, nganh_nghe, tai_khoan
from .cai_dat import THU_MUC_DU_LIEU as DL_APP
from .du_an import LoiDuAn
from .kien_thuc import slug
from .tai_lieu import la_link, trong
from .tim_lenh import lenh_cho_ai

AI_HOP_LE = ("claude", "antigravity", "codex", "deepseek")
KHOI_DOI = re.compile(r"<<<DOI\s*(\{.*\})\s*DOI>>>", re.S)
KHOI_HIEU = re.compile(r"<<<HIEU\s*MUC_DICH:(.*?)\nTOM_TAT:(.*?)HIEU>>>", re.S)


def _sach(ds, n: int = 11) -> list[dict]:
    """Danh sách người từ giao diện hoặc từ AI: cắt độ dài, bỏ dòng thiếu tên."""
    return [{"ten": str(p.get("ten") or p.get("vai") or "").strip()[:40], "vai": str(p.get("vai") or "").strip()[:40],
             "nhiem_vu": str(p.get("nhiem_vu") or "").strip()[:400], "chon": p.get("chon", True) is not False,
             "ai": str(p.get("ai") or ""), "ai_du_phong": str(p.get("ai_du_phong") or ""),
             "mo_hinh": p.get("mo_hinh"), "muc_nghi": p.get("muc_nghi")}
            for p in ds or [] if isinstance(p, dict) and (p.get("ten") or p.get("vai"))][:n]


def kiem_tai_lieu(ds) -> list[dict]:
    """Tài liệu tham khảo: nguon là link hoặc thư mục, tệp trên máy; yeu_cau là việc người dùng muốn làm với nó. AI được đọc mà không hỏi, nên chặn chỗ chứa mã đăng nhập."""
    ds = [{"nguon": str(x.get("nguon") or "").strip().strip('"'), "yeu_cau": str(x.get("yeu_cau") or "").strip()[:1000]} for x in ds or []]
    if any(x["yeu_cau"] and not x["nguon"] for x in ds):
        raise LoiDuAn("Có dòng tài liệu ghi yêu cầu nhưng chưa có link hoặc thư mục.")
    ds = [x for x in ds if x["nguon"]]
    if len(ds) > 20:
        raise LoiDuAn("Tối đa 20 tài liệu tham khảo. Nhiều tệp thì gom vào một thư mục.")
    nha = Path.home()
    for x in (x["nguon"] for x in ds):
        if la_link(x):
            try:
                u = urlsplit(x)
                dung = u.hostname and not u.username and (u.port or True) and not re.search(r"\s", x)
            except ValueError:
                dung = False
            if not dung:
                raise LoiDuAn(f"Link không đúng: {x}")
        elif not Path(x).is_absolute() or not Path(x).exists():
            raise LoiDuAn(f"Không thấy tài liệu: {x}. Link thì phải bắt đầu bằng https://, thư mục thì ghi đủ đường dẫn.")
        elif trong(str(nha), x) or trong(str(DL_APP), x) or trong(x, str(DL_APP)) or \
                (trong(x, str(nha)) and os.path.relpath(os.path.realpath(x), os.path.realpath(nha)).startswith(".")):
            raise LoiDuAn(f"{x} có chứa dữ liệu đăng nhập trên máy. Hãy chọn đúng thư mục tài liệu bên trong.")
    return ds


class PhanLapDoi:
    @property
    def _tep_nganh(self):
        return DL_APP / "nganh-nghe.json"

    # ---------- hộp Dự án mới ----------
    def lenh_nganh_nghe(self, d):
        return {"ds": [{"ma": k, "ten": v["ten"]} for k, v in nganh_nghe.ds(self._tep_nganh).items()],
                "hop": nganh_nghe.tim(self._tep_nganh, str(d.get("muc_dich") or ""))}

    def lenh_ai_san_sang(self, d):
        def xem(ai):
            if ai == "deepseek":
                co = deepseek.co_khoa(DL_APP)
                return {"ai": ai, "ten": "DeepSeek", "duoc": co, "mo_ta": "Trả tiền theo token" if co else "Chưa có key"}
            tt = tai_khoan.trang_thai(ai, self.cd["lenh_ai"], tai_khoan.env_ai(DL_APP, ai))
            return {"ai": ai, "ten": self.ten_ai(ai), "duoc": tt["da_dang_nhap"], "mo_ta": tt["mo_ta"].split(":")[0]}
        with ThreadPoolExecutor(3) as bo:
            return {"ds": list(bo.map(xem, AI_HOP_LE))}

    def lenh_tao_du_an(self, d):
        muc_dich = str(d.get("muc_dich") or "").strip()[:2000]
        ai_dung, tn = self._kiem_ds_ai(d.get("ai_dung") or AI_HOP_LE[:3]), d.get("ai_truong_nhom") or "claude"
        dp = d.get("ai_du_phong") or ""
        if muc_dich and (tn not in ai_dung or (dp and dp not in ai_dung)):
            raise LoiDuAn("Trưởng nhóm và AI dự phòng phải nằm trong các AI được dùng.")
        tai_lieu = kiem_tai_lieu(d.get("tai_lieu"))
        vp = (self.toa or self).mo_du_an(du_an.tao_du_an_moi(d.get("thu_muc_cha", ""), d.get("ten", "")))
        vp.db.dat_cd("tai_lieu", tai_lieu)
        if not muc_dich:
            vp.chia_ky_nang()
            return  # không mô tả: đội mặc định như mở dự án thường
        vp.db.dat_cd("muc_dich", muc_dich)
        vp.db.dat_cd("ai_dung", ai_dung)
        vp.db.sua("thanh_vien", "ma", "truong_nhom", {"ai": tn, "ai_du_phong": dp if dp != tn else ""})
        vp.db.chay("DELETE FROM thanh_vien WHERE la_truong_nhom=0")
        vp._goi_y_doi(str(d.get("nganh") or ""))
        vp._phat({"loai": "tai_lai"})

    # ---------- mở lần đầu một thư mục đã có dự án ----------
    def kiem_du_an_cu(self, lan_dau: bool):
        for t in self.ds_the():
            if t["loai"] == "tim_hieu" and t["dang"]:  # lần trước đóng giữa lúc đang đọc
                self.sua_the(t["id"], {"dang": False})
        bo_qua = {".git", du_an.THU_MUC_DU_LIEU, "README.md"}  # README: tệp duy nhất app tạo cho dự án mới
        if lan_dau and any(f.name not in bo_qua for f in Path(self.du_an["duong_dan"]).iterdir()):
            self.them_the("tim_hieu", {"nguoi": "truong_nhom", "ngan": "Dự án này có sẵn từ trước. Để Trưởng nhóm tìm hiểu?",
                                       "dang": False, "loi": "", "muc_dich": "", "tom_tat": ""})

    def the_tim_hieu(self, the: dict, d: dict):
        if d.get("chon") == "tim":
            if not the["dang"]:
                lenh_cho_ai(self.truong_nhom()["ai"], self.cd["lenh_ai"])  # chưa cài thì hỏi cài
                self.sua_the(the["id"], {"dang": True, "loi": ""})
                self._nen(self._tim_hieu, the["id"])
            return False
        if d.get("chon") == "luu":
            muc_dich = str(d.get("muc_dich") or "").strip()[:2000]
            if not muc_dich:
                raise LoiDuAn("Hãy ghi mục đích dự án.")
            kien_thuc.ghi_bo_nho(self.du_an["duong_dan"], "chung", "", "tim-hieu-du-an",
                                 "Dự án lúc mới nhận: đã xong gì, còn dở gì, chỗ chưa chắc", the["tom_tat"])
            self.db.dat_cd("muc_dich", muc_dich)
            self.he_thong("Đã lưu mục đích dự án, và phần tóm tắt vào Bộ nhớ chung cho cả đội.")
            self.phat_phan("du_an")
        return True

    def _tim_hieu(self, id_: int):
        goc = self.du_an["duong_dan"]
        # AI chỉ được đọc tệp, không chạy lệnh, nên app đưa sẵn phần lấy từ git
        tep = du_an.git(goc, "ls-files")[1].splitlines()
        tin = ("Tìm hiểu dự án này: để làm gì, ai dùng, đã xong gì, còn dở gì. Đọc README, tệp bàn giao, tiến độ, tài liệu trước, rồi đối chiếu với code. "
               "Không mở tệp chứa mật khẩu, khóa (.env, *.key…).\n\n"
               f"Lịch sử git (mới nhất trước):\n{du_an.git(goc, 'log', '-n', '40', '--date=short', '--format=%ad %s')[1][:6000]}\n\n"
               f"Thay đổi chưa commit:\n{du_an.git(goc, 'status', '--porcelain')[1][:2000] or '(không có)'}\n\n"
               f"Tệp trong dự án ({len(tep)}):\n" + "\n".join(tep)[:8000] + "\n\nTrả lời đúng một khối:\n"
               "<<<HIEU\nMUC_DICH: 1–3 câu\nTOM_TAT:\n**Đã xong**\n- …\n**Còn dở**\n- …\n**Chỗ chưa chắc**\n- …\n**Nên làm tiếp**\n- …\nHIEU>>>")
        tn = self.truong_nhom()
        kq = self._mot_luot(tn["ai"], goc, loi_dan.TIM_HIEU, tin, "chi_doc", self._chinh_sach_chi_doc(goc),
                            mo_hinh=tn["mo_hinh"] or "", muc_nghi=tn["muc_nghi"] or "")
        m = KHOI_HIEU.search(kq.get("van_ban") or "")
        if m:
            self.sua_the(id_, {"dang": False, "muc_dich": m[1].strip()[:2000], "tom_tat": m[2].strip()[:8000],
                               "ngan": "Trưởng nhóm đã tìm hiểu xong dự án. Đúng chưa?"})
        else:
            self.sua_the(id_, {"dang": False, "loi": str(kq.get("loi") or "Trưởng nhóm trả lời không đúng mẫu.")[:300]})

    # ---------- các AI được dùng ----------
    @staticmethod
    def _kiem_ds_ai(ds) -> list[str]:
        ds = [a for a in AI_HOP_LE if a in (ds or [])]
        if not ds:
            raise LoiDuAn("Chọn ít nhất một AI cho dự án.")
        return ds

    def dat_ai_dung(self, ds):
        ds = self._kiem_ds_ai(ds)
        for t in self.ds_tv():
            if t["ai"] not in ds:
                raise LoiDuAn(f"{t['ten']} đang dùng {self.ten_ai(t['ai'])}. Đổi AI cho người này trước rồi mới bỏ được.")
        self.db.dat_cd("ai_dung", ds)
        for t in self.ds_tv():
            self.db.sua("thanh_vien", "ma", t["ma"], {k: t[k] if t[k] in ds else "" for k in ("ai_du_phong", "ai_goc")})
        self.phat_phan("doi")

    # ---------- gợi ý đội ----------
    def lenh_goi_y_doi(self, d):
        self.can_du_an()
        if not self.db.lay_cd("muc_dich", ""):
            raise LoiDuAn("Hãy ghi mục đích dự án trước.")
        self._goi_y_doi(str(d.get("nganh") or ""))

    def _goi_y_doi(self, ma: str):
        """Ngành đã biết thì lấy từ bộ nhớ (không tốn lượt AI); chưa biết thì nhờ trưởng nhóm một lần rồi nhớ."""
        self.xoa_the_loai("lap_doi")
        n = nganh_nghe.ds(self._tep_nganh).get(ma)
        self.them_the("lap_doi", {"dang": True, "nho_san": bool(n), "doi": []}, luu=False)
        self._nen(*((self._the_lap_doi, ma, n) if n else (self._hoi_nganh,)))  # hỏi danh sách model mất vài giây

    def _hoi_nganh(self):
        tn = self.truong_nhom()
        tin = (f"Mục đích dự án: {self.db.lay_cd('muc_dich', '')}\n\nĐề xuất 3–5 nhân viên đúng chuyên môn của ngành này (không kể trưởng nhóm). "
               "ten: tên gọi ngắn; vai: chức danh thật trong ngành; nhiem_vu: một câu. Chỉ trả lời đúng một khối:\n"
               '<<<DOI\n{"nganh": "tên ngành ngắn gọn", "tu_khoa": ["5-10 từ khóa tiếng Việt nhận ra ngành này"], '
               '"doi": [{"ten": "...", "vai": "...", "nhiem_vu": "..."}]}\nDOI>>>')
        goc = self.du_an["duong_dan"]
        kq = self._mot_luot(tn["ai"], goc, "Bạn tư vấn nhân sự. Trả lời bằng tiếng Việt. Không cần đọc tệp nào.", tin, "chi_doc",
                            self._chinh_sach_chi_doc(goc))
        m = KHOI_DOI.search(kq.get("van_ban") or "")
        try:
            r = json.loads(m.group(1)) if m else {}
        except ValueError:
            r = {}
        doi = _sach(r.get("doi"), 6)
        if not doi:
            self.he_thong("Trưởng nhóm chưa gợi ý được đội theo ngành, app đưa đội chung để bạn sửa. " + str(kq.get("loi") or "")[:200])
            return self._the_lap_doi("", nganh_nghe.CHUNG)
        ten = str(r.get("nganh") or "").strip()[:60] or "Ngành khác"
        tu_khoa = r["tu_khoa"] if isinstance(r.get("tu_khoa"), list) else []
        nganh_nghe.nho(self._tep_nganh, slug(ten), ten, [ten, *tu_khoa], doi)
        self._the_lap_doi(slug(ten), nganh_nghe.ds(self._tep_nganh)[slug(ten)])

    def _ai_de_goi_y(self) -> tuple[list[str], list[str], list[str], dict]:
        """(AI còn dùng được, AI được phép, AI gần hết lượt, AI -> danh sách model). Mất vài giây, không tốn lượt."""
        dung = self.ai_dung()

        def hoi(ai):
            try:
                return self.lenh_ds_mo_hinh({"ai": ai})["ds"]
            except Exception:  # không hỏi được model thì vẫn lập đội, dùng model mặc định
                return []
        with ThreadPoolExecutor(4) as bo:
            mh = dict(zip(dung, bo.map(hoi, dung)))
        vang = [a for a in dung if self.so_luot.lay(self.khoa_luot(a)).get("muc") == "vang"]
        return [a for a in dung if self._ai_dung_duoc(a)] or dung, dung, vang, mh

    def _the_lap_doi(self, ma: str, n: dict):
        duoc, dung, vang, mh = self._ai_de_goi_y()
        doi = goi_y_ai.chon(n["doi"], duoc, dung, vang, mh)
        self.xoa_the_loai("lap_doi")
        self.them_the("lap_doi", {"dang": False, "nganh": ma, "ten_nganh": n["ten"], "doi": doi, "mo_hinh": mh})

    def the_lap_doi(self, the: dict, d: dict):
        if d.get("chon") != "lap":
            return True
        doi = _sach(d.get("doi"))
        chon = [p for p in doi if p["chon"]]
        da_co = {(t["ten"], t["vai"]) for t in self.ds_tv()}
        chon = [p for p in chon if (p["ten"], p["vai"]) not in da_co]
        if len(da_co) + len(chon) > 12:
            raise LoiDuAn("Đội tối đa 12 người.")
        for p in chon:  # kiểm hết trước khi thêm, để không thêm nửa chừng
            p["ai"], p["ai_du_phong"] = self._kiem_ai(p["ai"]), self._kiem_du_phong(p["ai_du_phong"], p["ai"])
        moi = []
        for p in chon:
            moi.append(self._ma_moi(p["vai"]))
            self.db.them("thanh_vien", {"ma": moi[-1], **{k: p[k] for k in ("ten", "vai", "nhiem_vu", "ai", "ai_du_phong")}, **self._kiem_mo_hinh(p),
                                        "la_truong_nhom": 0, "ky_nang": [], "thu_tu": len(self.ds_tv()), "nguoi_dung_tao": 1,
                                        "luc_tao": time.time()})
        n = nganh_nghe.ds(self._tep_nganh).get(the.get("nganh"))
        if n and doi:
            nganh_nghe.nho(self._tep_nganh, the["nganh"], n["ten"], n["tu_khoa"], doi)
        self.he_thong(f"Đã lập đội {len(chon)} nhân viên" + (f" theo ngành {the['ten_nganh']}. Chức danh đã được nhớ cho lần sau." if n else "."))
        self.phat_phan("doi")
        if self.db.mot("SELECT 1 AS c FROM tin WHERE nguoi='nguoi_dung'"):
            if moi:
                self.chia_ky_nang(moi)
        else:
            self.chia_ky_nang(xong=self._bat_dau)  # chia xong mới bắt đầu, để trưởng nhóm không phải mở phiên lại
        return True

    def _bat_dau(self):
        """Dự án mới: bấm Lập đội là bắt đầu luôn."""
        doc = "đọc tài liệu tham khảo và làm theo điều mình dặn ở từng tài liệu, " if self.db.lay_cd("tai_lieu", []) else ""
        self.lenh_gui_tin({"den": "truong_nhom", "noi_dung":
                           f"Bắt đầu dự án: {doc}hỏi lại mình những chỗ chưa rõ, rồi trình kế hoạch cho mình duyệt."})
