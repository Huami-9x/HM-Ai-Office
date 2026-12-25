"""Thiếu phần mềm nào thì hỏi cài phần đó đúng lúc dùng tới, cài xong làm tiếp được ngay không phải mở lại app."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_luong import NenLuong
from vanphong import cong_kiem, p_them, tim_lenh


class NhanRa(unittest.TestCase):
    def test_vua_cai_trong_luc_app_mo_thi_thay_ngay(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"PATH": ""}), \
                mock.patch.object(tim_lenh, "_path_moi_nhat", lambda: t):
            self.assertFalse(tim_lenh.co_chuong_trinh("vua_cai"))
            self.assertEqual(os.environ["PATH"], "")
            (Path(t) / "vua_cai.exe").touch(mode=0o755)
            self.assertTrue(tim_lenh.co_chuong_trinh("vua_cai"))
            self.assertEqual(os.environ["PATH"], t, "lệnh git, npm chạy sau đó cũng phải thấy")

    def test_lam_moi_path_chi_them_phan_moi(self):
        co, moi = os.pathsep.join(("/a", "/B")), os.pathsep.join(("/B/", "", "/moi", "/moi"))
        with mock.patch.dict(os.environ, {"PATH": co}), mock.patch.object(tim_lenh, "_path_moi_nhat", lambda: moi):
            for _ in range(2):  # gọi lại thì không dài thêm, nếu không thì AI bị mở lại mỗi lượt
                tim_lenh.lam_moi_path()
                self.assertEqual(os.environ["PATH"], os.pathsep.join((co, "/moi")))

    def test_lenh_test_cua_du_an_thay_phan_mem_vua_cai(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ):
            tep = Path(t) / ("vua_cai.cmd" if os.name == "nt" else "vua_cai")
            tep.write_text("@echo chay duoc\n" if os.name == "nt" else "#!/bin/sh\necho chay duoc\n", "utf-8")
            tep.chmod(0o755)
            self.assertNotEqual(cong_kiem.chay_lenh_shell("vua_cai", t + "/..")[0], 0)
            with mock.patch.object(tim_lenh, "_path_moi_nhat", lambda: t):
                self.assertEqual(cong_kiem.chay_lenh_shell("vua_cai", t + "/.."), (0, "chay duoc"))


class AiDangMo(NenLuong):
    def hoi(self, tin):
        so = len(self.vp.db.nhieu("SELECT id FROM tin WHERE nguoi='truong_nhom'"))
        self.lenh("gui_tin", den="truong_nhom", noi_dung=tin)
        r = self.cho(lambda: self.vp.db.nhieu("SELECT noi_dung FROM tin WHERE nguoi='truong_nhom'")[so:], mo_ta="trả lời")
        self.cho(lambda: not self.vp.kn_dang_chay("truong_nhom"), mo_ta="hết lượt")
        return r[-1]["noi_dung"], self.vp.kn["truong_nhom"]

    def test_vua_cai_thi_luot_sau_goi_duoc_va_van_nho_chuyen_cu(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ):
            (Path(t) / "vua_cai.exe").touch(mode=0o755)
            _, kn = self.hoi("chào")
            dap, kn2 = self.hoi("#TÌM vua_cai")
            self.assertEqual(dap, "vua_cai: không thấy")
            self.assertIs(kn2, kn, "không cài gì thì không mở lại AI")
            phien = lambda: self.vp.db.mot("SELECT ma_phien FROM phien WHERE thanh_vien='truong_nhom'")["ma_phien"]
            cu = phien()
            with mock.patch.object(tim_lenh, "_path_moi_nhat", lambda: t):
                dap, kn3 = self.hoi("#TÌM vua_cai")
                self.assertEqual(dap, "vua_cai: thấy")
                self.assertEqual(phien(), cu, "giữ phiên, không mở phiên mới tốn token")
                self.assertIs(self.hoi("chào")[1], kn3)


class HoiCai(NenLuong):
    def _go_ai(self):
        """Máy chưa cài AI nào. Trả về hàm "cài xong"."""
        cu = self.vp.cd.du_lieu["lenh_ai"]
        self.vp.cd.du_lieu["lenh_ai"] = {}
        vo = mock.patch.object(tim_lenh, "tim", lambda ten: None)
        vo.start()

        def cai():
            vo.stop()
            self.vp.cd.du_lieu["lenh_ai"] = cu
        return cai

    def test_thieu_git_thi_chua_tao_gi_va_cai_xong_lam_lai_duoc(self):
        d = {"ten": "Dự án mới", "thu_muc_cha": str(self.goc)}
        with mock.patch.object(tim_lenh, "co_chuong_trinh", lambda ten: False):
            for lenh, ts in (("tao_du_an", d), ("mo_du_an", {"duong_dan": str(self.da)})):
                r = self.vp.xu_ly(lenh, dict(ts))
                self.assertEqual((r["ok"], r["thieu"]["ma"], r["thieu"]["ten"]), (False, "git", "Git"), lenh)
        self.assertFalse((self.goc / "du-an-moi").exists())
        self.assertTrue(self.vp.xu_ly("tao_du_an", dict(d))["ok"])

    def test_thieu_ai_thi_giu_tin_cai_xong_chay_tiep(self):
        cai = self._go_ai()
        try:
            r = self.vp.xu_ly("gui_tin", {"den": "truong_nhom", "noi_dung": "chào"})
            self.assertTrue(r["ok"])
            self.assertEqual((r["thieu"]["ma"], r["thieu"]["lam_tiep"]), ("claude", ["ket_noi_lai", {"ma": "truong_nhom"}]))
            tn = lambda: next(t for t in self.vp.xem_doi() if t["ma"] == "truong_nhom")
            self.cho(lambda: tn()["thieu"], mo_ta="khung chat biết thiếu gì")
            self.assertEqual(tn()["thieu"], "Claude Code")
            r = self.vp.xu_ly(*r["thieu"]["lam_tiep"])
            self.assertEqual((r["ok"], r["thieu"]["ma"]), (False, "claude"), "bấm làm tiếp mà chưa cài xong")
            the = self.vp.them_the("tim_hieu", {"nguoi": "truong_nhom", "dang": False, "loi": ""})
            for lenh, ts, ma in (("tra_loi_the", {"id": the["id"], "chon": "tim"}, "claude"), ("dang_nhap", {"ai": "codex"}, "codex"), ("tro_ly_gui", {"noi_dung": "chào"}, "claude")):
                self.vp.cd.du_lieu["tro_ly_ai"] = "deepseek"  # chạy bằng Claude Code
                self.assertEqual(self.vp.xu_ly(lenh, ts)["thieu"]["ma"], ma)
        finally:
            cai()
        self.assertTrue(self.vp.xu_ly("ket_noi_lai", {"ma": "truong_nhom"})["ok"])
        self.cho(lambda: self.vp.db.mot("SELECT ma FROM luot WHERE trang_thai='xong'"), mo_ta="tin cũ tự chạy")
        self.assertEqual(tn()["thieu"], "")

    def test_nut_mo_trang_tai_chi_mo_trang_trong_danh_sach(self):
        with mock.patch("webbrowser.open") as mo:
            for ma, x in tim_lenh.PHAN_MEM.items():
                self.lenh("tai_ai", ai=ma)
                mo.assert_called_with(x[2])
            mo.reset_mock()
            self.assertFalse(self.vp.xu_ly("tai_ai", {"ai": "https://la.example"})["ok"])
            mo.assert_not_called()

    def test_vua_cai_ai_thi_trang_tai_khoan_het_ghi_chua_cai(self):
        self.vp.goc.phien_ban_cli = {"claude": "", "antigravity": "1.0", "codex": ""}
        with mock.patch.object(p_them, "phien_ban", lambda ai, lenh: "2.0"):
            self.assertEqual(self.lenh("tai_khoan")["phien_ban"], {"claude": "2.0", "antigravity": "1.0", "codex": "2.0"})


if __name__ == "__main__":
    unittest.main()
