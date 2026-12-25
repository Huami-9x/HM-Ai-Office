"""Danh sách việc khai trong kế hoạch: kiểm trước khi nhận, chia đều cho người cùng vai, gợi ý thêm người (mục 7).

Mỗi việc giữ tên trường như bảng việc (ma, tieu_de, nguoi, giai_doan, bi_chan_boi, pham_vi) để giao diện vẽ chung một kiểu;
thêm "cho" là câu nói việc bắt đầu lúc nào."""

import itertools
import re

from . import git_viec, goi_y_ai
from .du_an import LoiDuAn
from .p_mcp import _ds
from .tim_lenh import co_chuong_trinh
from .xet_lenh import goi_cai


def xep_dot(ds: list[dict]) -> tuple[dict, dict]:
    """(mã việc -> đợt, 0 là làm ngay; mã việc -> mọi việc phải xong trước nó, kể cả gián tiếp)."""
    con = {v["ma"]: set(v["bi_chan_boi"]) or {x["ma"] for x in ds if x["giai_doan"] < v["giai_doan"]} for v in ds}
    dot, truoc = {}, {}
    while con:
        toi = [m for m, t in con.items() if t <= dot.keys()]
        if not toi:
            raise LoiDuAn("Các việc " + ", ".join(map(str, con)) + " đang đợi vòng nhau (việc không khai doi thì đợi mọi giai đoạn trước). Sửa lại doi hoặc giai_doan.")
        so = max(dot.values(), default=-1) + 1
        for m in toi:
            t = con.pop(m)
            truoc[m] = t.union(*(truoc[x] for x in t))
            dot[m] = so
    return dot, truoc


class PhanSoDo:
    def kh_doc_viec(self, ds, so_gd: int) -> list[dict]:
        """Danh sách việc trưởng nhóm khai khi trình kế hoạch. Sai chỗ nào thì từ chối để trưởng nhóm sửa ngay trong lượt."""
        if not all(isinstance(x, dict) for x in ds or []):
            raise LoiDuAn("viec phải là danh sách, mỗi việc có ten, nguoi, giai_doan, pham_vi (và doi nếu phải đợi).")
        kq = []
        for i, x in enumerate(ds or [], 1):
            ten, ma = str(x.get("ten") or "").strip()[:200], str(x.get("nguoi") or "").strip()
            pv, gd = [git_viec._chuan(p) for p in _ds(x.get("pham_vi"))], int(x.get("giai_doan") or 1)
            t = self.tv(ma)
            if not ten:
                raise LoiDuAn(f"Việc {i} chưa có tên.")
            if not t or t["la_truong_nhom"]:
                raise LoiDuAn(f"Việc {i} ({ten}): Không có nhân viên mã {ma}. Đội: " + (", ".join(y["ma"] for y in self.ds_tv() if not y["la_truong_nhom"]) or "chưa có ai, gọi phan_vai trước"))
            if not pv:
                raise LoiDuAn(f"Việc {i} ({ten}) chưa có pham_vi, ví dụ [\"src/auth/**\"].")
            if not 1 <= gd <= so_gd:
                raise LoiDuAn(f"Việc {i} ({ten}) ghi giai đoạn {gd}, nhưng cac_buoc có {so_gd} giai đoạn.")
            self.giu_doc_lap(ma, pv)
            doi = [int(m.strip().lstrip("#")) for m in _ds(x.get("doi"))]
            for m in doi:
                if m == i or not 1 <= m <= len(ds):
                    raise LoiDuAn(f"Việc {i} ({ten}) đợi việc {m}, không có việc đó. doi là số thứ tự trong danh sách, tính từ 1.")
            kq.append({"ma": i, "tieu_de": ten, "nguoi": ma, "giai_doan": gd, "bi_chan_boi": doi, "pham_vi": pv})
        _, truoc = xep_dot(kq)
        for v in kq:
            v["cho"] = "đợi việc " + ", ".join(map(str, v["bi_chan_boi"])) if v["bi_chan_boi"] else "đợi xong giai đoạn trước" if truoc[v["ma"]] else "làm ngay"
        for a, b in itertools.combinations(kq, 2):
            cn = a["ma"] not in truoc[b["ma"]] and b["ma"] not in truoc[a["ma"]] and git_viec.chong_nhau(a["pham_vi"], b["pham_vi"])
            if cn:
                raise LoiDuAn(f"Việc {a['ma']} ({a['tieu_de']}) và việc {b['ma']} ({b['tieu_de']}) làm cùng lúc mà trùng tệp: {cn[0][0]} ↔ {cn[0][1]}. "
                              "Chia phạm vi không giao nhau, hoặc cho việc này đợi việc kia.")
        chuyen, _ = self.kh_chia_deu([dict(v) for v in kq])
        if chuyen:
            v, cu, moi = chuyen[0]
            raise LoiDuAn(f"{self.tv(moi)['ten']} đang trống trong lúc {self.tv(cu)['ten']} ôm nhiều việc làm được cùng lúc (việc {v['ma']}: {v['tieu_de']}). "
                          f"Giao bớt cho {moi}, hoặc đặt doi nếu việc đó thật sự cần kết quả của việc khác.")
        return kq

    def kh_doc_can(self, web, may) -> list[dict]:
        """Trình duyệt và phần mềm trưởng nhóm xin trong kế hoạch, để người dùng duyệt một lần. "co": đã bật, hay máy có sẵn."""
        if not all(isinstance(x, dict) for x in [*(web or []), *(may or [])]):
            raise LoiDuAn("can_trinh_duyet và can_phan_mem phải là danh sách, mỗi mục có đủ các trường đã khai.")
        kq = []
        for x in web or []:
            t = self.tv(str(x.get("nguoi") or "").strip())
            if not t or t["la_truong_nhom"]:
                raise LoiDuAn(f"can_trinh_duyet: Không có nhân viên mã {x.get('nguoi')}.")
            kq.append({"loai": "trinh_duyet", "nguoi": t["ma"], "ten": t["ten"], "de": str(x.get("de_lam_gi") or "")[:300], "co": bool(t["dung_chrome"])})
        for x in may or []:
            ten, goi, lenh = (str(x.get(k) or "").strip()[:300] for k in ("ten", "lenh_goi", "lenh_cai"))
            if not ten:
                raise LoiDuAn("can_phan_mem: mỗi phần mềm phải có ten.")
            co = bool(goi) and co_chuong_trinh(goi)
            if lenh and not co and not goi_cai(lenh, self.du_an["duong_dan"]):
                raise LoiDuAn(f"can_phan_mem: lenh_cai của {ten} phải là một lệnh cài đơn giản bằng winget, npm hoặc pip, ví dụ "
                              "winget install --id Gyan.FFmpeg -e. Không có trong ba kho đó thì để trống lenh_cai.")
            kq.append({"loai": "phan_mem", "ten": ten, "de": str(x.get("de_lam_gi") or "")[:300], "lenh_cai": lenh, "co": co})
        return kq

    @staticmethod
    def kh_chu_can(can: list[dict]) -> str:
        """Mục "Cần dùng" trong bản chữ của kế hoạch, cho người phản biện, Trợ lý và sổ kế hoạch. Phải đứng cuối: thẻ duyệt cắt nó ra để vẽ ô tick."""
        return "\n\nCần dùng\n" + "\n".join(
            (f"- Trình duyệt cho {x['ten']}" if x["loai"] == "trinh_duyet" else f"- {x['ten']}") + f": {x['de']} "
            + ("(đã có)" if x["co"] else "(chưa bật)" if x["loai"] == "trinh_duyet" else f"(chưa có, cài bằng: {x['lenh_cai']})" if x["lenh_cai"] else "(chưa có, bạn tự cài)")
            for x in can) if can else ""

    def kh_bat_can(self, can: list[dict], bo: set[int]) -> str:
        """Người dùng vừa duyệt: bật trình duyệt cho đúng người, nhớ các gói được cài. Trả về lời báo cho trưởng nhóm."""
        thieu = [(i, x) for i, x in enumerate(can) if not x["co"]]
        for i, x in thieu:
            if x["loai"] == "trinh_duyet" and i not in bo and self.tv(x["nguoi"]):
                self.lenh_sua_thanh_vien({"ma": x["nguoi"], "dung_chrome": True})
        cai = [x["lenh_cai"] for i, x in thieu if x["loai"] == "phan_mem" and x["lenh_cai"] and i not in bo]
        self.db.dat_cd("cai_duyet", sorted(set().union(*(goi_cai(l, self.du_an["duong_dan"]) for l in cai))))
        khong = [f"trình duyệt cho {x['ten']}" if x["loai"] == "trinh_duyet" else f"cài {x['ten']}" for i, x in thieu if i in bo]
        return (("\n\nNgười dùng đã cho cài, app không hỏi lại nếu chạy đúng các lệnh này:\n" + "\n".join(f"- {l}" for l in cai)
                 + "\nGhi lệnh vào muc_tieu của việc cần nó. Cài xong thì kết thúc lượt: từ lượt sau mới gọi được bằng tên.") if cai else "") \
            + (f"\n\nNgười dùng không cho: {', '.join(khong)}. Tìm cách làm không cần tới, không được thì hỏi lại." if khong else "")

    def kh_chia_deu(self, ds: list[dict]) -> tuple[list, list[dict]]:
        """Trong một đợt mỗi người một việc: việc dư chuyển cho người cùng vai đang trống, sửa thẳng vào ds.
        Trả về ([(việc, người cũ, người mới)], các vai còn thiếu người)."""
        dot, _ = xep_dot(ds)
        vai = {t["ma"]: (t["vai"] or t["ma"]).strip().lower() for t in self.ds_tv() if not t["la_truong_nhom"]}
        chuyen, thieu = [], {}
        for d in sorted(set(dot.values())):
            ban, du = set(), []
            for v in ds:
                if dot[v["ma"]] == d:
                    du.append(v) if v["nguoi"] in ban else ban.add(v["nguoi"])
            con = []
            for v in du:
                moi = next((m for m in vai if vai[m] == vai.get(v["nguoi"]) and m not in ban), "")
                if moi:
                    chuyen.append((v, v["nguoi"], moi))
                    v["nguoi"] = moi
                    ban.add(moi)
                else:
                    con.append(v["nguoi"])
            for k in {vai.get(m) for m in con} - {None}:  # None: người đã rời đội từ lúc trình
                cung = [m for m in con if vai.get(m) == k]
                if len(cung) > thieu.get(k, {"so": 0})["so"]:
                    ma = max(cung, key=cung.count)
                    thieu[k] = {"nguoi": ma, "viec": cung.count(ma) + 1, "so": len(cung), "ai": self._kh_ai(self.tv(ma))}
        return chuyen, list(thieu.values())

    def _kh_ai(self, t: dict) -> str:
        """AI cho người thêm vào: cùng AI với người đang ôm việc; AI đó gần hết hoặc hết lượt thì AI khác hợp vai (không tự chọn DeepSeek)."""
        vang = [a for a in self.ai_dung() if self.so_luot.lay(self.khoa_luot(a)).get("muc") == "vang"]
        duoc = [a for a in self.ai_dung() if a != "deepseek" and a not in vang and self._ai_dung_duoc(a)]
        if t["ai"] in duoc or not duoc:
            return t["ai"]
        return goi_y_ai.chon([{"vai": t["vai"]}], duoc, self.ai_dung(), vang, {})[0]["ai"]

    def kh_chu_viec(self, ds: list[dict] | None) -> str:
        """Cách chia việc bằng chữ, cho người phản biện và trưởng nhóm đọc."""
        return "\n\nChia việc (số, tên, người làm, giai đoạn, bắt đầu khi nào, tệp được sửa)\n" + "\n".join(
            f"{v['ma']}. {v['tieu_de']} | {(self.tv(v['nguoi']) or {}).get('ten', '?')} ({v['nguoi']}) | giai đoạn {v['giai_doan']} | {v['cho']} | {', '.join(v['pham_vi'])}"
            for v in ds) if ds else ""

    def lenh_kh_them_nguoi(self, d):
        """Người dùng bấm "Thêm 1 người" trên thẻ duyệt kế hoạch: thêm một người cùng vai rồi chia lại việc trên sơ đồ."""
        self.can_du_an()
        the = self.lay_the(int(d.get("id") or 0)) or {}
        x = next((x for x in the.get("thieu") or [] if x["nguoi"] == d.get("nguoi")), None)
        goc = x and self.tv(x["nguoi"])
        if not goc:
            raise LoiDuAn("Kế hoạch này không còn thiếu người ở vai đó.")
        ten, da_co = re.sub(r"\s*\d+$", "", goc["ten"]), {t["ten"] for t in self.ds_tv()}
        ai = d.get("ai") or x["ai"]
        self.lenh_them_thanh_vien({"ten": next(f"{ten} {i}" for i in itertools.count(2) if f"{ten} {i}" not in da_co), "vai": goc["vai"], "nhiem_vu": goc["nhiem_vu"],
                                   "ai": ai, **({k: goc[k] for k in ("mo_hinh", "muc_nghi")} if ai == goc["ai"] else {})})
        _, thieu = self.kh_chia_deu(the["viec"])
        self.sua_the(the["id"], {"viec": the["viec"], "thieu": thieu})
