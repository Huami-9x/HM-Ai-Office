"""Sổ kế hoạch và báo cáo để xem lại cả dự án, sửa nhanh không cần kế hoạch."""

import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_luong import NenLuong  # noqa: E402

from vanphong.du_an import LoiDuAn  # noqa: E402

VIEC = {"nguoi": "laptrinh1", "tieu_de": "Sửa phép cộng", "muc_tieu": "cộng sai số âm", "tieu_chi_xong": ["cộng đúng"], "pham_vi": ["tinh_toan.py"]}
BC = {"tieu_de": "App đã biết chia", "da_lam": ["Thêm nút chia"], "da_kiem": ["Chạy 5 bài, đạt hết"], "chua_kiem": []}


class KeHoach(NenLuong):
    def setUp(self):
        super().setUp()
        del self.vp.ke_hoach_da_duyet
        self.tn = self.vp.truong_nhom()
        self.vp.phan_viec = lambda: None  # không chạy AI

    def duyet(self, ten, *buoc):
        self.vp.cc_trinh_ke_hoach(None, self.tn, {"tieu_de": ten, "ban_se_co": "app", "cac_buoc": list(buoc)})
        the = next(x for x in self.vp.ds_the() if x["loai"] == "duyet_ke_hoach")
        self.vp.xep_hang = lambda *a, **k: None
        self.lenh("tra_loi_the", id=the["id"], chon="cho_phep")

    def giao(self, **k):
        self.vp.cc_giao_viec(None, self.tn, {**VIEC, **k})
        return self.vp.db.mot("SELECT * FROM viec ORDER BY ma DESC")

    def xong(self, ma):
        self.vp.db.sua("viec", "ma", ma, {"trang_thai": "cho_duyet", "tep_doi": ["tinh_toan.py"]})
        self.vp._xong_viec(ma, None, "xong")

    def the(self, loai):
        return [x for x in self.vp.ds_the() if x["loai"] == loai]

    def test_so_ke_hoach_giu_bao_cao(self):
        self.duyet("Làm máy tính", "Lõi: cộng trừ", "Giao diện: nút")
        a = self.giao()
        self.assertEqual(a["giai_doan"], 1)
        self.xong(a["ma"])
        self.vp.cc_bao_cao_hoan_thanh(None, self.tn, BC)
        self.lenh("tra_loi_the", id=self.the("bao_cao")[0]["id"], chon="ok")
        self.vp.het_ke_hoach()
        self.duyet("Thêm màu", "Màu: nền tối")
        ds = self.vp.xem_ke_hoach()
        self.assertEqual([(x["moc"], x["ten"], x["ten_gd"], x["co_bao_cao"]) for x in ds],
                         [(0, "Làm máy tính", ["Lõi", "Giao diện"], True), (a["ma"], "Thêm màu", ["Màu"], False)])
        bc = self.lenh("bao_cao_ke_hoach", moc=0)["bao_cao"]
        self.assertEqual((bc["ngan"], bc["muc"]["da_lam"]), ("App đã biết chia", ["Thêm nút chia"]), "bấm Đã xem rồi vẫn mở lại được")

    def test_sua_nhanh_khong_can_ke_hoach(self):
        with self.assertRaises(LoiDuAn):
            self.giao()
        self.duyet("Làm máy tính", "Lõi")
        self.xong(self.giao()["ma"])
        self.vp.cc_bao_cao_hoan_thanh(None, self.tn, BC)
        self.vp.het_ke_hoach()  # người dùng nhắn báo lỗi
        hang = []
        self.vp.xep_hang = lambda *a, **k: hang.append(a)
        v = self.giao(sua_nhanh=True, giai_doan=2)
        self.assertEqual(v["giai_doan"], 0)
        self.assertEqual(self.vp.xem_tien_do()["mo"], 1, "tính vào kế hoạch vừa xong, không đếm lại cả dự án")
        self.vp.db.sua("viec", "ma", v["ma"], {"tom_tat": "Cộng số âm đã đúng"})
        self.xong(v["ma"])
        self.assertFalse(self.vp.db.mot("SELECT 1 AS c FROM viec WHERE thu>0"), "không giao chạy thử")
        self.assertEqual(hang, [], "không gọi trưởng nhóm thêm lượt")
        self.assertEqual((self.the("bao_cao")[0]["ngan"], self.the("bao_cao")[0]["chu"]), ("Đã sửa xong: Sửa phép cộng", "Cộng số âm đã đúng"))
        self.assertEqual(self.lenh("bao_cao_ke_hoach", moc=0)["bao_cao"]["ngan"], "App đã biết chia", "báo cáo lớn còn nguyên")

    def test_sua_nhanh_van_phai_cho_khi_nguoi_dung_muon_ke_hoach(self):
        self.lenh("lap_ke_hoach")
        with self.assertRaises(LoiDuAn):
            self.giao(sua_nhanh=True)
        self.duyet("Làm máy tính", "Lõi")
        self.vp.db.dat_cd("ke_hoach_duyet", None)
        for i in range(3):
            self.giao(sua_nhanh="true", pham_vi=[f"a{i}.py"])
        with self.assertRaises(LoiDuAn):
            self.giao(sua_nhanh=True, pham_vi=["b.py"])
        self.vp.cc_trinh_ke_hoach(None, self.tn, {"tieu_de": "x", "ban_se_co": "app", "cac_buoc": ["a"]})
        self.vp.db.chay("UPDATE viec SET trang_thai='xong'")
        with self.assertRaises(LoiDuAn):
            self.giao(sua_nhanh=True, pham_vi=["b.py"])

    def test_du_an_cu_dung_lai_tu_tin_nhan(self):
        db = self.vp.db
        db.chay("DELETE FROM cai_dat_du_an WHERE khoa='ke_hoach_ds'")
        tin = lambda luc, nguoi, den, noi: db.them("tin", {"loai": "tin", "nguoi": nguoi, "den": den, "noi_dung": noi, "luc": luc})
        viec = lambda luc: db.them("viec", {"tieu_de": "x", "giai_doan": 1, "trang_thai": "xong", "luc_tao": luc, "luc_cap_nhat": luc})
        viec(1)
        tin(2, "truong_nhom", "nguoi_dung", "Kế hoạch: App lọc mic\n\nBạn sẽ có\napp\n\nCác bước\n- Lõi: lọc\n- Vỏ: nút")
        tin(3, "nguoi_dung", "truong_nhom", "Đã duyệt kế hoạch.")
        tin(3, "nguoi_dung", "truong_nhom", "Đã duyệt kế hoạch.")
        viec(4)
        tin(5, "truong_nhom", "nguoi_dung", "**App chạy được**\n\n**Đã làm**\n- Lọc mic")
        tin(6, "nguoi_dung", "truong_nhom", "Đã duyệt kế hoạch.")
        viec(7)
        db.dat_cd("ke_hoach_duyet", 2)
        db.dat_cd("ke_hoach_chu", "# Nền tối\n\n## Bối cảnh\nx")
        self.assertEqual([(x["moc"], x["ten"], x["ten_gd"], x["co_bao_cao"]) for x in self.vp.xem_ke_hoach()],
                         [(1, "App lọc mic", ["Lõi", "Vỏ"], True), (2, "Nền tối", [], False)])
        self.assertIn("- Lọc mic", self.lenh("bao_cao_ke_hoach", moc=1)["bao_cao"]["chu"])


if __name__ == "__main__":
    unittest.main()
