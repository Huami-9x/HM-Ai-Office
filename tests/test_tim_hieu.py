"""Thẻ "Tìm hiểu dự án này" khi mở lần đầu một thư mục đã có dự án."""

import unittest

from test_luong import NenLuong
from vanphong import kien_thuc

TRA = {"van_ban": "Đây:\n<<<HIEU\nMUC_DICH: App tính toán cho lớp học\nTOM_TAT:\n## Đã xong\n- Phép cộng\n## Còn dở\n- Giao diện\nHIEU>>>"}


class TimHieu(NenLuong):
    GIU_TIM_HIEU = True

    def bam(self, kq):
        self.goi = []
        self.vp._mot_luot = lambda *a, **k: (self.goi.append(a), kq)[1]
        self.lenh("tra_loi_the", id=self.the("tim_hieu")["id"], chon="tim")
        return self.cho(lambda: (t := self.the("tim_hieu")) and not t["dang"] and t, mo_ta="tìm hiểu xong")

    def test_tim_hieu_roi_nguoi_dung_sua_va_luu(self):
        the = self.bam(TRA)
        self.assertEqual((the["muc_dich"], "Còn dở" in the["tom_tat"]), ("App tính toán cho lớp học", True))
        self.assertIn("dau", self.goi[0][3], "gửi kèm lịch sử git")
        self.assertIn("tinh_toan.py", self.goi[0][3])
        self.assertEqual(self.goi[0][4], "chi_doc")
        self.assertEqual(self.vp.db.lay_cd("muc_dich", ""), "", "chưa duyệt thì chưa lưu")
        self.assertFalse(self.vp.xu_ly("tra_loi_the", {"id": the["id"], "chon": "luu", "muc_dich": " "})["ok"])
        self.lenh("tra_loi_the", id=the["id"], chon="luu", muc_dich="App tính cho học sinh")
        self.assertEqual(self.vp.db.lay_cd("muc_dich"), "App tính cho học sinh")
        self.assertIn("tim-hieu-du-an.md", kien_thuc.muc_luc_cho_ai(str(self.da), "chung"))
        self.assertIsNone(self.the("tim_hieu"))

    def test_loi_thi_thu_lai_duoc(self):
        self.assertIn("hết lượt", self.bam({"loi": "hết lượt"})["loi"])
        self.assertTrue(self.bam({"van_ban": "không theo mẫu"})["loi"])
        the = self.bam(TRA)
        self.assertEqual((the["loi"], the["muc_dich"]), ("", "App tính toán cho lớp học"))

    def test_chi_hien_lan_dau_va_khong_ket_khi_dong_giua_luc_doc(self):
        the = self.the("tim_hieu")
        self.vp.sua_the(the["id"], {"dang": True})
        self.lenh("mo_du_an", duong_dan=str(self.da))
        self.assertFalse(self.the("tim_hieu")["dang"])
        self.lenh("tra_loi_the", id=the["id"], chon="khong")
        self.lenh("mo_du_an", duong_dan=str(self.da))
        self.assertIsNone(self.the("tim_hieu"))

    def test_du_an_moi_khong_hien(self):
        self.lenh("tao_du_an", thu_muc_cha=str(self.goc), ten="moi tinh", muc_dich="")
        self.assertIsNone(self.the("tim_hieu"))


if __name__ == "__main__":
    unittest.main()
