"""Bộ cài .exe: không bao giờ tự xóa dữ liệu của người dùng, và khớp với tên app dùng khi chạy."""

import re
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


class BoCai(unittest.TestCase):
    def setUp(self):
        self.iss = (GOC / "dong-goi" / "bo-cai.iss").read_text("utf-8-sig")
        self.chay = (GOC / "chay.py").read_text("utf-8")

    def muc(self, ten):
        return re.search(rf"^\[{ten}\]\n(.*?)(?=^\[|\Z)", self.iss, re.M | re.S)[1]

    def test_nang_ban_va_go_chi_xoa_phan_cua_app(self):
        """du-lieu và ky-nang có thứ người dùng tạo ra: chỉ được xóa khi họ đồng ý lúc gỡ."""
        for ten in ("InstallDelete", "UninstallDelete"):
            xoa = re.findall(r'Name: "([^"]+)"', self.muc(ten))
            self.assertTrue(xoa, ten)
            for x in xoa:
                self.assertRegex(x, r"^\{app\}\\(vanphong|giao_dien|python|__pycache__)$", ten)
        for d in self.muc("InstallDelete").strip().splitlines():
            self.assertIn("Check: DaCai", d, "cài lần đầu không xóa gì trong thư mục người dùng chọn")

    def test_ky_nang_nguoi_dung_sua_khong_bi_de(self):
        d = next(x for x in self.muc("Files").splitlines() if "ky-nang" in x and "DestDir" in x and "Excludes" not in x)
        self.assertIn("comparetimestamp", d)
        self.assertIn("uninsneveruninstall", d)

    def test_ten_khop_voi_app(self):
        khoa = re.search(r"^AppMutex=(.+)$", self.iss, re.M)[1]
        self.assertIn(f'CreateMutexW(None, False, "{khoa}")', self.chay, "bộ cài biết app đang mở")
        ma = re.search(r'SetCurrentProcessExplicitAppUserModelID\("(.+?)"\)', self.chay)[1]
        loi_tat = self.muc("Icons").strip().splitlines()
        self.assertEqual(len(loi_tat), 2, "menu Start và Desktop")
        for d in loi_tat:
            self.assertIn(f'AppUserModelID: "{ma}"', d, "ghim thanh tác vụ mở đúng app")


if __name__ == "__main__":
    unittest.main()
