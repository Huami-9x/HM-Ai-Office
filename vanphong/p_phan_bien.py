"""Phản biện kế hoạch trước khi trình người dùng (tài liệu tổng hợp mục 7): một AI khác hãng với trưởng nhóm đọc kế hoạch và code
trong phiên mới, tối đa 2 vòng. Chỗ hai bên chưa thống nhất thì ghi trên thẻ duyệt cho người dùng chọn."""

import time

from .p_kiem_dinh import doc_xet, tach_loi
from .p_viec import cac_buoc

SO_GOP_Y = 5
THOI_HAN = 600
LD_SOAT = ("Bạn là người phản biện độc lập, chưa biết gì về phần bàn bạc trước đó. Chỉ đọc, không sửa gì, không chạy lệnh. "
           "Trả lời bằng tiếng Việt, lời thường: người đọc không biết lập trình.\n"
           "Đọc yêu cầu và bản kế hoạch, rồi mở code trong thư mục hiện tại để kiểm (dự án mới thì có thể còn trống). Tìm: chỗ làm theo sẽ hỏng "
           "hoặc không ra đúng thứ người dùng muốn; bước còn thiếu; giả định sai so với code; cách đơn giản hơn; phần không có cách nào biết là đã đạt; chia việc sai thứ tự hoặc bắt đợi nhau không cần thiết.\n"
           f"Chỉ nêu chỗ đáng sửa trước khi làm, nhiều nhất {SO_GOP_Y}, nặng nhất trước. Không góp ý câu chữ, không khen, không đoán mò, không đòi thêm tính năng người dùng chưa nhờ.\n"
           "Mỗi góp ý đúng một dòng, đúng mẫu:\n- [nghiêm trọng|nên sửa] bước hoặc mục nào của kế hoạch | vấn đề và hậu quả | nên đổi thế nào\n"
           "Mỗi phần một câu ngắn, dưới 25 từ, một góp ý chỉ nói một chuyện.\n"
           "Không có gì đáng sửa thì ghi đúng: Không có góp ý.")
LD_XEM_LAI = ("Bạn là người phản biện độc lập. Chỉ đọc, không sửa gì, không chạy lệnh. Trả lời bằng tiếng Việt, lời thường: người đọc không biết lập trình.\n"
              "Bạn nhận các góp ý cho bản kế hoạch trước, trả lời của trưởng nhóm và bản kế hoạch mới. Mở code ra kiểm khi cần. "
              "Không nêu góp ý mới. Với mỗi góp ý viết đúng một dòng:\n"
              "- RÚT K1 | lý do (bản mới đã ổn, hoặc trưởng nhóm nói đúng)\n"
              "- GIỮ K1 | lý do (làm theo bản mới vẫn hỏng ở đâu, vì sao lý do của trưởng nhóm chưa đúng)\nLý do một câu ngắn, dưới 25 từ.")


def _dung_mau(chu: str) -> bool:
    dong = [d for d in chu.splitlines() if d.strip()]  # kèm giải thích dài thường là không đọc được
    return bool(tach_loi(chu)) or bool(dong) and len(dong) <= 2 and dong[-1].strip().startswith("Không có góp ý")


def _dong(x: dict) -> str:
    return f"{x['ma']} [{x['muc']}] {x['vi_tri']} | {x['mo_ta']} | {x['cach_sua']}"


class PhanPhanBien:
    def pb_bat(self) -> bool:
        return bool(self.db.lay_cd("phan_bien_ke_hoach", True))

    def pb_ai(self) -> list[str]:
        """AI được mời phản biện: khác hãng với trưởng nhóm, còn lượt, không tính tiền theo token."""
        return [a for a in self._ai_kiem_dinh() if a != (self.truong_nhom() or {}).get("ai")]

    def pb_buoc(self) -> str:
        """doc: đang đọc bản đầu; cho_sua: chờ trưởng nhóm trả lời góp ý; xem_lai: đang đọc bản sửa; xong: đã trình, chưa được duyệt."""
        return (self.db.lay_cd("phan_bien") or {}).get("buoc", "")

    def the_ke_hoach(self, ma_tv: str, tieu_de: str, chu: str, tom_tat: str = "", ds: list | None = None, viec: list | None = None):
        """Trình người dùng: tin trong chat và thẻ duyệt, kèm kết quả phản biện nếu có."""
        self.them_tin("tin", ma_tv, f"Kế hoạch: {tieu_de}\n\n{chu}", den="nguoi_dung")
        if tom_tat:
            self.he_thong(f"Phản biện kế hoạch: {tom_tat}" + "".join(
                f"\n- Chưa thống nhất, {x['vi_tri']}: {x['mo_ta']}" for x in ds or [] if x["lech"]))
        self.them_the("duyet_ke_hoach", {"nguoi": ma_tv, "ngan": f"Kế hoạch: {tieu_de}", "chi_tiet": chu, "anh": self.anh_cho_the([], chu),
                                         "can_dung": self.db.lay_cd("ke_hoach_can", []),
                                         **({"phan_bien": {"chu": tom_tat, "ds": ds or []}} if tom_tat else {}),
                                         **({"viec": viec, "ten_gd": cac_buoc(chu), "thieu": self.kh_chia_deu(viec)[1]} if viec else {})})

    def pb_nhan(self, ma_tv: str, tieu_de: str, chu: str, tra_loi, viec: list) -> bool:
        """Trưởng nhóm gửi kế hoạch. True: đang nhờ phản biện, thẻ duyệt hiện sau. False: đã trình người dùng luôn."""
        pb, buoc = self.db.lay_cd("phan_bien") or {}, self.pb_buoc()
        ly_do = ""
        if self.pb_bat():
            ly_do = "Bản này trưởng nhóm vừa sửa lại sau khi trình bạn, chưa phản biện lại." if buoc == "xong" else \
                "" if self.pb_ai() else "Chưa phản biện: không có AI khác hãng với trưởng nhóm còn lượt trong dự án này."
        if ly_do or not self.pb_bat():
            if buoc != "xong":
                self.db.dat_cd("phan_bien", None)
            self.the_ke_hoach(ma_tv, tieu_de, chu, ly_do, viec=viec)
            return False
        moi = {"nguoi": ma_tv, "tieu_de": tieu_de, "chu": chu, "viec": viec, "buoc": "doc", "luc": time.time()}
        if buoc in ("cho_sua", "xem_lai"):
            tl = {str(x.get("ma", "")).strip().upper(): x for x in tra_loi or [] if isinstance(x, dict)}
            for x in pb["ds"]:
                y = tl.get(x["ma"], {})
                if y or buoc == "cho_sua":
                    x["sua"], x["ly_do"] = str(y.get("quyet_dinh")).lower() == "sua", str(y.get("ly_do") or "(trưởng nhóm không trả lời)").strip()[:1000]
            moi.update({"buoc": "xem_lai", "ds": pb["ds"], "ai": pb["ai"]})
        else:
            self.he_thong(f"Đang nhờ {self.ten_ai(self.pb_ai()[0])} phản biện kế hoạch «{tieu_de}» trước khi trình bạn.")
        self.db.dat_cd("phan_bien", moi)
        self._nen(self._pb_chay, moi["luc"])
        return True

    def _pb_hoi(self, loi_dan: str, tin: str, dung_mau, uu_tien: str = "") -> tuple[str, str]:
        """(AI đã trả lời, câu trả lời), hoặc ("", lý do không hỏi được). AI này hỏng thì hỏi AI kế."""
        du_an, ly_do = self.du_an["duong_dan"], "không còn AI khác hãng nào có lượt"
        for ai in sorted(self.pb_ai(), key=lambda a: a != uu_tien):
            kq = self._mot_luot(ai, du_an, loi_dan, tin, "chi_doc", self._chinh_sach_chi_doc(du_an), THOI_HAN)
            chu = (kq.get("van_ban") or "").strip()
            if not kq.get("loi") and dung_mau(chu):
                return ai, chu
            ly_do = f"{self.ten_ai(ai)}: {str(kq.get('loi') or 'trả lời không đúng mẫu')[:200]}"
        return "", ly_do

    def _pb_chay(self, luc: float):
        pb = self.db.lay_cd("phan_bien") or {}
        if pb.get("luc") != luc or pb["buoc"] not in ("doc", "xem_lai"):
            return
        lai = pb["buoc"] == "xem_lai"
        nhan = self.db.nhieu("SELECT noi_dung FROM tin WHERE nguoi='nguoi_dung' ORDER BY id DESC LIMIT 8")
        tin = ("Người dùng nhắn gần đây (cũ trước, mới sau):\n" + "\n".join(f"- {r['noi_dung'][:1500]}" for r in reversed(nhan))
               + f"\n\nBản kế hoạch{' mới' if lai else ''}: {pb['tieu_de']}\n{pb['chu']}{self.kh_chu_viec(pb.get('viec'))}"
               + ("\n\nCác góp ý và trả lời:\n" + "\n".join(
                   f"{_dong(x)}\n  Trưởng nhóm ({'đã sửa' if x['sua'] else 'giữ nguyên'}): {x['ly_do']}" for x in pb["ds"]) if lai else ""))
        ai, chu = self._pb_hoi(LD_XEM_LAI, tin, doc_xet, pb["ai"]) if lai else self._pb_hoi(LD_SOAT, tin, _dung_mau)
        if (self.db.lay_cd("phan_bien") or {}).get("luc") != luc:
            return  # trong lúc đọc, trưởng nhóm đã gửi bản mới hoặc người dùng bấm Lập kế hoạch
        if lai:
            xet = doc_xet(chu) if ai else {}
            for x in pb["ds"]:
                kq = xet.get(int(x["ma"][1:]), ("", ""))
                x["lech"], x["xet"] = kq[0] != "RÚT" if ai else not x["sua"], kq[1]
            return self._pb_trinh(pb, "" if ai else f" Người phản biện chưa xem lại được bản sửa ({chu}).")
        if not ai:
            self.db.dat_cd("phan_bien", None)  # trình lại thì thử phản biện lại
            return self.the_ke_hoach(pb["nguoi"], pb["tieu_de"], pb["chu"], f"Chưa phản biện được ({chu}). Kế hoạch này mới chỉ có trưởng nhóm xem.", viec=pb.get("viec"))
        pb.update({"ai": ai, "ds": [{**x, "ma": f"K{i}"} for i, x in enumerate(tach_loi(chu)[:SO_GOP_Y], 1)]})
        if not pb["ds"]:
            return self._pb_trinh(pb)
        self.db.dat_cd("phan_bien", {**pb, "buoc": "cho_sua"})
        self.he_thong(f"{self.ten_ai(ai)} có {len(pb['ds'])} góp ý cho kế hoạch «{pb['tieu_de']}», trưởng nhóm đang xem lại.")
        self._pb_nhan_tn(pb, "Người phản biện độc lập góp ý bản kế hoạch bạn vừa gửi.")

    def _pb_nhan_tn(self, pb: dict, dau: str):
        self.xep_hang(pb["nguoi"], 0, f"{dau} Người dùng chưa thấy kế hoạch.\n\n" + "\n".join(_dong(x) for x in pb["ds"])
                      + "\n\nKiểm từng góp ý bằng code thật, đừng gật cho xong. Đúng thì sửa kế hoạch; sai hoặc không đáng thì giữ nguyên và nói vì sao. "
                        "Góp ý cần người dùng quyết thì hoi_nguoi_dung trước. Rồi gọi lại trinh_ke_hoach với bản kế hoạch đầy đủ, kèm tra_loi_phan_bien: "
                        "mỗi góp ý một mục {ma: \"K1\", quyet_dinh: \"sua\" hoặc \"giu\", ly_do}. Lý do một câu ngắn bằng lời thường vì người dùng sẽ đọc. Góp ý kéo thêm tính năng người dùng không nhờ thì giữ nguyên. Chưa giao việc.")

    def _pb_trinh(self, pb: dict, them: str = ""):
        self.db.dat_cd("phan_bien", {"buoc": "xong"})
        n, m, ten = len(pb["ds"]), sum(x["lech"] for x in pb["ds"]), self.ten_ai(pb["ai"])
        self.the_ke_hoach(pb["nguoi"], pb["tieu_de"], pb["chu"], (
            f"{ten} có {n} góp ý: {n - m} đã thống nhất" + (f", {m} chỗ chờ bạn chọn." if m else ".") if n
            else f"{ten} đã đọc kế hoạch, không có góp ý.") + them, pb["ds"], pb.get("viec"))

    def pb_sau_luot(self):
        """Sau lượt trưởng nhóm: có góp ý mà quên trình lại thì nhắc một lần, vẫn quên thì trình bản cũ để người dùng chọn từng chỗ."""
        pb = self.db.lay_cd("phan_bien") or {}
        if pb.get("buoc") != "cho_sua" or self.co_dang_cho(pb["nguoi"]) or any(x["loai"] == "hoi" for x in self.ds_the()):
            return
        if not pb.get("nhac"):
            self.db.dat_cd("phan_bien", {**pb, "nhac": 1})
            return self._pb_nhan_tn(pb, "Bạn chưa trình lại kế hoạch sau các góp ý sau.")
        for x in pb["ds"]:
            x.update({"sua": False, "ly_do": "(trưởng nhóm không trả lời)", "lech": True, "xet": ""})
        self._pb_trinh(pb)

    def pb_noi_lai(self):
        """App tắt giữa lúc phản biện: nhờ trưởng nhóm gửi lại, người dùng bấm chạy tiếp thì mới chạy."""
        pb = self.db.lay_cd("phan_bien") or {}
        if pb.get("buoc") in ("doc", "xem_lai"):
            self.db.dat_cd("phan_bien", {**pb, "buoc": "cho_sua"} if pb["buoc"] == "xem_lai" else None)
            self.xep_hang(pb["nguoi"], 0, "App đã tắt giữa lúc kế hoạch của bạn đang được phản biện. Gọi lại trinh_ke_hoach với đúng bản này"
                          + (", kèm lại tra_loi_phan_bien" if pb["buoc"] == "xem_lai" else "") + f":\n\n{pb['tieu_de']}\n{pb['chu']}{self.kh_chu_viec(pb.get('viec'))}", day=False)
