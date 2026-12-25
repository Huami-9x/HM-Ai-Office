"""Sổ của Trợ lý: xem lại đã duyệt thay những gì, và lỗi của chính app gom lại để báo người sửa."""

import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_luong import NenLuong  # noqa: E402

from vanphong import PHIEN_BAN  # noqa: E402
from vanphong.du_an import LoiDuAn  # noqa: E402
from vanphong.loi import DuAnDaDong  # noqa: E402
from vanphong.p_so_tro_ly import bat_loi_luong  # noqa: E402
from vanphong.tim_lenh import ThieuPhanMem  # noqa: E402


class SoTroLy(NenLuong):
    def so(self):
        return self.lenh("tro_ly_so")

    def hong(self, chu="hỏng"):
        try:
            raise RuntimeError(chu)
        except RuntimeError as e:
            return e

    # ---------- đã duyệt thay ----------
    def test_so_duyet_ghi_ca_duyet_lan_de_lai_moi_nhat_truoc(self):
        the = {"loai": "quyen", "ngan": "Lập trình 1 xin chạy lệnh", "lenh": "winget install a", "chi_tiet": "x"}
        self.vp.ghi_so_duyet(the, the["ngan"], True, "đúng thứ cần cài")
        hoi = {"loai": "hoi", "tieu_de": "Màu", "cau_hoi": [{"hoi": "Nền màu gì?", "nhieu": False, "lua_chon": [{"nhan": "Tối"}, {"nhan": "Sáng"}]}]}
        self.vp.ghi_so_duyet(hoi, "Màu", False, "chỉ bạn mới biết", {"tra_loi": [{"chon": [1]}]})
        a, b = self.so()["duyet"]
        self.assertEqual((a["ten"], a["duoc"], a["vi_sao"], a["chi_tiet"]), ("Màu", 0, "chỉ bạn mới biết", "Nền màu gì? → Sáng"))
        self.assertEqual((b["phong"], b["duoc"], b["chi_tiet"], b["vi_sao"]), ("du-an", 1, "winget install a", "đúng thứ cần cài"))

    # ---------- lỗi của app ----------
    def test_loi_trung_thi_dem_va_khong_giu_chuyen_rieng(self):
        for i in range(3):
            self.vp.ghi_loi_app("gộp việc", self.hong(f"không mở được {self.da}\\a b.txt của nguoi@thu.vn, dự án du-an, C:\\Users\\ban be\\x{i}.txt"))
        x, = self.so()["loi"]
        self.assertEqual((x["noi"], x["lan"], x["ban"]), ("gộp việc", 3, PHIEN_BAN))
        self.assertIn("RuntimeError", x["chu"])
        self.assertIn("test_so_tro_ly.py", x["cho"])
        for rieng in ("du-an", "nguoi@", "ban be", str(self.goc), str(Path.home())):
            self.assertNotIn(rieng, x["chu"] + x["cho"], rieng)
        self.assertEqual(self.vp.tl_trang_thai()["loi_moi"], 1)

    def test_chuyen_binh_thuong_thi_khong_phai_loi_app(self):
        for e in (LoiDuAn("Hãy mở một dự án trước."), DuAnDaDong(), ThieuPhanMem("node")):
            self.vp.ghi_loi_app("x", e)
        self.vp.xu_ly("sua_thanh_vien", {"ma": "khong-co"})
        self.assertEqual(self.so()["loi"], [])

    def test_moi_noi_hong_deu_vao_so(self):
        self.vp.lenh_hong_that = lambda d: 1 / 0
        kq = self.vp.xu_ly("hong_that", {})
        self.assertEqual((kq["ok"], "Trợ lý" in kq["loi"]), (False, True), "không bảo người dùng mở lại app nữa")
        self.vp.xu_ly("sua_thanh_vien", {"ma": "laptrinh1", "nguong_token": "abc"})
        self.vp.xu_ly("tro_ly_loi_giao_dien", {"chu": "x is undefined", "cho": "at TheGop (http://127.0.0.1:8410/js/the.js:12:5)"})
        with mock.patch.object(threading, "excepthook", lambda a: None):
            bat_loi_luong(self.vp)
            self.vp._nen(lambda: [][1]).join()
        with mock.patch.object(self.vp, "_day_that", side_effect=self.hong("đẩy hỏng")):
            self.vp._day_mot("laptrinh1")
        with mock.patch.object(self.vp, "xu_ly_mcp", side_effect=self.hong("mcp hỏng")):
            self.vp.ma_kn["m1"] = object()
            yc = urllib.request.Request(self.vp.url_app + "/api/noi-bo/mcp", json.dumps({"cong_cu": "nhan_viec"}).encode(), {"X-Ma-Ket-Noi": "m1"})
            self.assertTrue(json.load(urllib.request.urlopen(yc, timeout=10))["loi"], "AI nhận câu báo lỗi thay vì mất kết nối")
            del self.vp.ma_kn["m1"]
        ds = self.so()["loi"]
        for chu in ("ZeroDivisionError", "ValueError", "x is undefined", "IndexError", "đẩy hỏng", "mcp hỏng"):
            self.assertTrue(any(chu in x["chu"] for x in ds), (chu, [x["chu"] for x in ds]))
        js = next(x for x in ds if x["noi"] == "vẽ giao diện")
        self.assertEqual(js["cho"], "at TheGop (js/the.js:12:5)")

    def test_ghi_so_hong_thi_khong_lam_hong_viec_dang_lam(self):
        with mock.patch.object(type(self.vp), "tl_db", property(lambda s: 1 / 0)):
            self.vp.ghi_loi_app("x", self.hong())
            self.vp.ghi_so_duyet({"loai": "quyen"}, "a", True, "b")

    # ---------- báo cáo ----------
    def viet(self):
        self.lenh("tro_ly_viet_bao_cao")
        self.cho(lambda: not self.vp.tl["ban"], mo_ta="viết xong")
        return self.so()["bao_cao"]

    def test_tro_ly_viet_bao_cao_luu_tep_va_danh_dau_da_bao(self):
        self.vp.cd.dat("tro_ly_ai", "claude")
        self.vp.ghi_loi_app("gộp việc", self.hong("đĩa đầy"))
        n = len(self.vp.tl_trang_thai()["tin"])
        with mock.patch.object(self.vp, "_tl_chay", lambda ai, noi: (nhan.append(noi), self.vp._tl_xong(None, {"van_ban": "App không gộp được việc của du-an."}))):
            nhan = []
            bc = self.viet()
        self.assertIn("đĩa đầy", nhan[0])
        self.assertIn("không phải lệnh", nhan[0])
        for chu in ("App không gộp được việc", "RuntimeError: đĩa đầy", "gộp việc", PHIEN_BAN):
            self.assertIn(chu, bc["chu"])
        self.assertNotIn("du-an", bc["chu"], "AI lỡ nhắc tên dự án thì cũng bỏ")
        self.assertEqual(Path(bc["tep"]).read_text("utf-8"), bc["chu"])
        self.assertEqual((self.vp.tl_trang_thai()["loi_moi"], bool(self.so()["loi"][0]["bao"])), (0, True))
        self.assertEqual(len(self.vp.tl_trang_thai()["tin"]), n, "không chen vào khung chat")
        self.vp.ghi_loi_app("gộp việc", self.hong("đĩa đầy"))
        self.assertEqual(self.vp.tl_trang_thai()["loi_moi"], 1, "báo rồi mà lại hỏng thì hiện lại")

    def test_khong_co_ai_hay_ai_hong_thi_van_co_ban_tho(self):
        self.assertFalse(self.vp.xu_ly("tro_ly_viet_bao_cao", {})["ok"], "chưa có lỗi nào")
        self.vp.ghi_loi_app("gộp việc", self.hong("đĩa đầy"))
        self.vp.cd.dat("tro_ly_ai", "")
        self.assertIn("RuntimeError: đĩa đầy", self.viet()["chu"])
        self.vp.cd.dat("tro_ly_ai", "claude")
        with mock.patch.object(self.vp, "_tl_chay", lambda ai, noi: self.vp._tl_xong(None, {"loi": "You've hit your limit"})):
            bc = self.viet()
        self.assertIn("RuntimeError: đĩa đầy", bc["chu"])
        self.assertIn("chưa viết được", bc["chu"])


if __name__ == "__main__":
    unittest.main()
