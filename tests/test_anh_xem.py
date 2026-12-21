"""Ảnh cần người dùng xem bằng mắt phải hiện ngay trên thẻ, không bắt họ đi tìm thư mục."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from test_luong import NenLuong
from vanphong.du_an import LoiDuAn

PNG = b"\x89PNG\r\n\x1a\n"


class AnhXem(NenLuong):
    def setUp(self):
        super().setUp()
        self.goc = Path(self.vp.du_an["duong_dan"])
        self.mau = self.goc / "mau"
        self.mau.mkdir()
        for ten in ("mau_a", "mau_b", "mau_c"):
            (self.mau / f"{ten}.png").write_bytes(PNG + ten.encode())

    def ten(self, anh):
        return [a["ten"] for a in anh]

    def goi(self, cong_cu, **ts):
        self.lenh("gui_tin", den="truong_nhom", noi_dung=f"#GỌI {cong_cu} " + json.dumps(ts, ensure_ascii=False))

    HOI = [{"hoi": "Chọn mẫu nào?", "lua_chon": [{"nhan": "Mẫu A"}, {"nhan": "Mẫu B"}]}]

    def test_cau_hoi_kem_anh(self):
        self.goi("hoi_nguoi_dung", cau_hoi=self.HOI, anh=["mau/mau_a.png", str(self.mau / "mau_b.png")])
        the = self.cho(lambda: self.the("hoi"), mo_ta="thẻ hỏi")
        self.assertEqual(self.ten(the["anh"]), ["mau_a", "mau_b"])
        self.assertEqual((self.vp.thu_muc_anh() / the["anh"][0]["tep"]).read_bytes(), PNG + b"mau_a")

    def test_do_anh_trong_chu(self):
        do = lambda chu: self.ten(self.vp.anh_cho_the([], chu))
        self.assertEqual(do(f"Bạn chọn mẫu nào? (Ảnh: mau_a.png và mau_b.png trong thư mục {self.mau})"), ["mau_a", "mau_b"])
        self.assertEqual(do(f"**Xem ảnh** 01 và 02 trong thư mục `{self.mau}`. Mẫu A do Trợ lý chọn."), ["mau_a", "mau_b", "mau_c"])
        self.assertEqual(do(f"Đã sửa `{self.mau}`"), [], "không nhắc tới ảnh thì thôi")
        self.assertEqual(do("Bạn xem giúp mình nhé"), [])
        self.assertEqual(do(f"Xem dự án ở `{self.goc}`"), [])

    def test_khong_lay_ngoai_du_an_va_tep_gia_anh(self):
        ngoai = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, ngoai, True)
        (ngoai / "rieng.png").write_bytes(PNG)
        (self.mau / "gia.png").write_text("không phải ảnh", encoding="utf-8")
        for x in (str(ngoai / "rieng.png"), str(ngoai), "../rieng.png", "mau/khong_co.png"):
            with self.assertRaises(LoiDuAn, msg=x):
                self.vp.anh_cho_the([x])
        self.assertEqual(self.vp.anh_cho_the([], f"Xem ảnh {ngoai / 'rieng.png'}"), [])
        self.assertEqual(self.vp.anh_cho_the(["mau/gia.png"]), [])

    def test_nhan_trong_chat_thi_bung_the_xem(self):
        self.lenh("gui_tin", den="truong_nhom", noi_dung=f"Xem ảnh trong `{self.mau}`")  # CLI giả nhắc lại lời người dùng
        the = self.cho(lambda: self.the("xem_anh"), mo_ta="thẻ xem ảnh")
        self.assertEqual(len(the["anh"]), 3)
        self.lenh("tra_loi_the", id=the["id"], chon="ok")
        self.assertIsNone(self.the("xem_anh"))

    def test_anh_da_co_tren_the_khac_thi_khong_bung_them(self):
        anh = self.vp.anh_cho_the(["mau"])
        self.vp.them_the("hoi", {"nguoi": "truong_nhom", "cau_hoi": [], "anh": anh})
        self.vp.the_anh_moi("truong_nhom", anh[:2], "x")
        self.assertIsNone(self.the("xem_anh"))

    def test_the_gop_lay_anh_vua_doi_va_tu_duyet_van_cho_xem(self):
        self.giao()
        gop = self.cho(lambda: self.the("gop", viec=1), mo_ta="thẻ gộp")
        self.assertEqual(gop["anh"], [])
        self.cho(lambda: not self.vp.kn_dang_chay("truong_nhom"), mo_ta="rảnh")
        tm = Path(self.viec(1)["thu_muc"])
        (tm / "man_hinh.png").write_bytes(PNG + b"moi")
        from vanphong.du_an import git
        git(str(tm), "add", "-A")
        git(str(tm), "-c", "user.name=t", "-c", "user.email=t@vi-du.vn", "commit", "-m", "anh")
        self.vp._de_xuat_gop(1, "Bạn được gì: màn hình mới", [], da_ra_soat=True)
        self.assertEqual(self.ten(self.the("gop")["anh"]), ["man_hinh"])
        self.vp.sua_the(self.the("gop")["id"], {"canh_bao": []})
        self.assertTrue(self.vp.tu_gop(self.the("gop")))
        self.assertEqual(self.ten(self.the("xem_anh")["anh"]), ["man_hinh"])
        self.cho(lambda: self.viec(1)["trang_thai"] == "xong", mo_ta="gộp xong")


if __name__ == "__main__":
    unittest.main()
