"""agy giữ tài khoản có từ lúc mở và báo hết lượt như câu trả lời thường."""
import os
import unittest
from pathlib import Path

from test_luong import NenLuong


class DoiTaiKhoanAgy(NenLuong):
    def setUp(self):
        super().setUp()
        self.tk = Path(self.vp.du_an["duong_dan"]).parent / "tai-khoan-agy.txt"
        self.tk.write_text("cu", encoding="utf-8")
        os.environ["GIA_AGY_TK"] = str(self.tk)
        self.addCleanup(os.environ.pop, "GIA_AGY_TK", None)
        self.lenh("sua_thanh_vien", ma="truong_nhom", ai="antigravity", ai_du_phong="codex")

    def nhan(self, chu):
        so = len(self.tra_loi())
        self.lenh("gui_tin", den="truong_nhom", noi_dung=chu)
        return so

    def tra_loi(self):
        return [x["noi_dung"] for x in self.vp.db.nhieu("SELECT noi_dung FROM tin WHERE nguoi='truong_nhom' ORDER BY id")]

    def test_doi_tai_khoan_thi_mo_lai_va_lam_tiep(self):
        self.nhan("một")
        self.cho(lambda: len(self.tra_loi()) == 1 and not self.vp.kn_dang_chay("truong_nhom"), mo_ta="lượt đầu")
        self.tk.write_text("moi", encoding="utf-8")
        self.nhan("hai")
        self.cho(lambda: len(self.tra_loi()) == 2, mo_ta="tự mở lại, trả lời bằng tài khoản mới")
        self.assertNotIn("quota", " ".join(self.tra_loi()))
        self.assertEqual(self.vp.tv("truong_nhom")["ai"], "antigravity", "tài khoản mới còn lượt: không đổi sang dự phòng")
        self.assertIsNone(self.the("het_luot"))

    def test_het_that_thi_sang_du_phong(self):
        self.nhan("một")
        self.cho(lambda: len(self.tra_loi()) == 1 and not self.vp.kn_dang_chay("truong_nhom"), mo_ta="lượt đầu")
        self.tk.write_text("het", encoding="utf-8")
        self.nhan("hai")
        self.cho(lambda: self.vp.tv("truong_nhom")["ai"] == "codex", mo_ta="đổi sang AI dự phòng")


if __name__ == "__main__":
    unittest.main()
