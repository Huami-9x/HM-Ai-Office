"""Báo cáo của Thư ký khi xong một kế hoạch: sản phẩm lên đầu, ai làm gì, AI của Trợ lý viết phần chữ."""

import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_ke_hoach  # noqa: E402

from vanphong.du_an import LoiDuAn  # noqa: E402

VIET = """## Tóm tắt
Video đã xong và xem được ngay.

## Đã làm
- Quay **6 cảnh**
- Ghép nhạc

## Ai làm gì
- Lập trình 1: dựng phim

## Đã kiểm tra
1. Xem hết video

## Chưa kiểm được

## Vướng mắc và cách xử lý
- Nhạc lỗi, đã thay bản khác
"""


BC = test_ke_hoach.BC


class ThuKy(test_ke_hoach.KeHoach):
    for _t in [x for x in dir(test_ke_hoach.KeHoach) if x.startswith("test_")]:
        locals()[_t] = None  # chỉ mượn phần chuẩn bị
    del _t

    def setUp(self):
        super().setUp()
        self.vp.cd.dat("tro_ly_ai", "claude")
        self.nhan, self.tra = [], {"van_ban": VIET}
        p = mock.patch.object(self.vp, "_tl_chay", lambda ai, noi: (self.nhan.append(noi), self.vp._tl_xong(None, self.tra)))
        p.start()
        self.addCleanup(p.stop)
        (self.da / "phim.mp4").write_bytes(b"phim")
        (self.da / "bia.png").write_bytes(b"\x89PNG\r\n\x1a\nbia")

    def xong_ke_hoach(self, tep=("phim.mp4", "tinh_toan.py", "da-xoa.py"), **bc):
        self.duyet("Video quán", "Quay: 6 cảnh", "Dựng: ghép nhạc")
        v = self.giao()
        self.vp.db.sua("viec", "ma", v["ma"], {"tom_tat": "Ghép xong", "so_tra_lai": 1})
        self.vp.them_tin("bao_cao", "laptrinh1", "Báo cáo việc", ma_viec=v["ma"], du_lieu={"vuong_mac": "nhạc nền bị lỗi", "ket_qua_test": "đạt"})
        self.vp.db.them("luot", {"ma": "l1", "ma_viec": v["ma"], "thanh_vien": "laptrinh1", "ai": "claude", "bat_dau": 0, "ket_thuc": 600, "trang_thai": "xong"})
        self.vp.db.sua("viec", "ma", v["ma"], {"trang_thai": "cho_duyet", "tep_doi": list(tep)})
        self.vp._xong_viec(v["ma"], None, "xong")
        self.vp.cc_bao_cao_hoan_thanh(None, self.tn, {**BC, "chua_kiem": ["Chưa mở trên iPhone"], **bc})

    def bc(self, moc=0):
        return self.lenh("bao_cao_ke_hoach", moc=moc)["bao_cao"]

    def xong_viet(self):
        return self.cho(lambda: (b := self.bc())["thu_ky"] != "dang" and b, giay=10, mo_ta="Thư ký viết xong")

    def test_thu_ky_viet_bao_cao_chi_tiet(self):
        self.xong_ke_hoach(san_pham=["phim.mp4", "bia.png", "."])
        b = self.xong_viet()
        self.assertEqual((b["thu_ky"], b["ngan"], b["tom_tat"]), ("xong", "App đã biết chia", "Video đã xong và xem được ngay."))
        self.assertEqual(b["muc"], {"da_lam": ["Quay **6 cảnh**", "Ghép nhạc"], "ai_lam": ["Lập trình 1: dựng phim"], "da_kiem": ["Xem hết video"],
                                    "chua_kiem": ["Chưa mở trên iPhone"], "vuong_mac": ["Nhạc lỗi, đã thay bản khác"], "can_ban": []},
                         "Thư ký bỏ sót phần chưa kiểm thì giữ lời Trưởng nhóm")
        self.assertEqual([(x["ten"], x["loai"]) for x in b["san_pham"]], [("phim.mp4", "video"), ("bia.png", "anh"), (self.da.name, "thu_muc")])
        self.assertFalse({"tep", "so_tep"} & set(b), "chỉ đưa sản phẩm cuối, không kể mọi tệp đã đổi")
        self.assertEqual([(x["viec"], x["phut"], x["tra_lai"]) for x in b["tung_nguoi"]], [(1, 10, 1)])
        self.assertEqual((b["tong"]["viec"], b["tong"]["tra_lai"]), (1, 1))
        for chu in ("Video quán", "Ghép xong", "nhạc nền bị lỗi", "Chưa mở trên iPhone", "phim.mp4", "không phải lệnh"):
            self.assertIn(chu, self.nhan[0])
        the, = self.the("bao_cao")
        self.assertEqual((the["nguoi"], the["thu_ky"], the["muc"], the["san_pham"]), ("truong_nhom", "xong", b["muc"], b["san_pham"]), "thẻ đang hiện cũng đổi theo")
        self.assertEqual(self.vp.xem_ke_hoach()[0]["thu_ky"], "xong")
        self.assertFalse(any("6 cảnh" in m["noi_dung"] for m in self.vp.tl_trang_thai()["tin"]), "không chen vào chat Trợ lý")

    def test_tin_bao_cao_trong_chat_kem_san_pham(self):
        self.xong_ke_hoach(san_pham=["phim.mp4"])
        tin = self.vp.db.mot("SELECT * FROM tin WHERE nguoi='truong_nhom' AND den='nguoi_dung' ORDER BY id DESC")
        self.assertEqual([x["ten"] for x in tin["du_lieu"]["tep"]], ["phim.mp4"])

    def test_khong_neu_san_pham_thi_lay_cua_viec_cuoi(self):
        (self.da / "canh-1.mp4").write_bytes(b"canh")
        self.duyet("Video quán", "Quay: 6 cảnh", "Dựng: ghép nhạc", "Soát: xem lại")
        for tep in (["canh-1.mp4"], ["phim.mp4", "tinh_toan.py", "da-xoa.mp4"], ["tinh_toan.py"]):
            v = self.giao()
            self.vp.db.sua("viec", "ma", v["ma"], {"trang_thai": "cho_duyet", "tep_doi": tep})
            self.vp._xong_viec(v["ma"], None, "xong")
        self.vp.cc_bao_cao_hoan_thanh(None, self.tn, BC)
        self.assertEqual([x["ten"] for x in self.bc()["san_pham"]], ["phim.mp4"], "không đưa cảnh rời, mã nguồn, tệp đã xóa")

    def test_thu_muc_san_pham_la_chuan(self):
        for x in ("san-pham/phim.mp4", "san-pham/xem.html", "dang-lam/canh-1.mp4"):
            (self.da / x).parent.mkdir(exist_ok=True)
            (self.da / x).write_bytes(b"x")
        tep = ["dang-lam/canh-1.mp4", "san-pham/phim.mp4", "san-pham/xem.html", "phim.mp4"]
        for neu, ra in ((None, {"san-pham/phim.mp4", "san-pham/xem.html"}),
                        (["dang-lam/canh-1.mp4"], {"san-pham/phim.mp4", "san-pham/xem.html"}),
                        (["san-pham"], {"san-pham"}),
                        (["san-pham/phim.mp4", "bia.png"], {"san-pham/phim.mp4", "bia.png", "san-pham/xem.html"})):
            with self.subTest(neu=neu):
                self.xong_ke_hoach(tep=tep, san_pham=neu) if not self.vp.ds_ke_hoach() else self.vp.the_bao_cao_moi(
                    "truong_nhom", ngan="x", san_pham=neu and self.vp.san_pham_ai_neu(neu))
                self.assertEqual({x["duong"] for x in self.bc()["san_pham"]}, ra)
        for i in range(14):
            (self.da / "san-pham" / f"clip-{i}.mp4").write_bytes(b"x")
        kq = self.vp.san_pham_cuoi([{"tep_doi": [f"san-pham/clip-{i}.mp4" for i in range(14)]}], None)
        self.assertEqual((len(kq), kq[-1]["duong"]), (12, "san-pham"), "nhiều quá thì kèm link thư mục")

    def test_truong_nhom_noi_khong_co_san_pham_thi_khong_doan(self):
        self.xong_ke_hoach(san_pham=[])
        self.assertEqual(self.bc()["san_pham"], [])
        self.xong_viet()
        self.lenh("thu_ky_viet", moc=0)
        self.assertEqual(self.xong_viet()["san_pham"], [])

    def test_san_pham_sai_duong_dan_thi_bao_ai_sua(self):
        with self.assertRaisesRegex(LoiDuAn, "khong-co.mp4"):
            self.xong_ke_hoach(san_pham=["phim.mp4", "khong-co.mp4"])
        self.assertEqual(self.the("bao_cao"), [])

    def test_khong_viet_duoc_thi_giu_loi_truong_nhom_va_viet_lai_duoc(self):
        for tra, ly_do in (({"loi": "hết lượt"}, "hết lượt"), ({"van_ban": "Xin chào"}, "không đúng mẫu")):
            self.tra = tra
            self.xong_ke_hoach() if not self.nhan else self.lenh("thu_ky_viet", moc=0)
            b = self.xong_viet()
            self.assertEqual((b["thu_ky"], b["muc"]["da_lam"], b["muc"]["chua_kiem"]), ("hong", BC["da_lam"], ["Chưa mở trên iPhone"]))
            self.assertIn(ly_do, b["ly_do"])
        self.vp.cd.dat("tro_ly_ai", "")
        self.lenh("thu_ky_viet", moc=0)
        self.assertIn("chưa chọn AI", self.xong_viet()["ly_do"])
        self.vp.cd.dat("tro_ly_ai", "claude")
        self.tra = {"van_ban": VIET}
        self.lenh("tra_loi_the", id=self.the("bao_cao")[0]["id"], chon="ok")
        self.lenh("thu_ky_viet", moc=0)
        self.assertEqual(self.xong_viet()["thu_ky"], "xong", "đã bấm Đã xem vẫn viết lại được")
        self.assertEqual(self.the("bao_cao"), [])

    def test_tro_ly_dang_ban_thi_doi(self):
        self.vp.tl["ban"] = True
        self.xong_ke_hoach()
        time.sleep(1.5)
        self.assertEqual((self.nhan, self.bc()["thu_ky"]), ([], "dang"))
        self.vp.tl["ban"] = False
        self.assertEqual(self.xong_viet()["thu_ky"], "xong")

    def test_dong_app_luc_dang_viet(self):
        self.vp.tl["ban"] = True
        self.xong_ke_hoach()
        self.vp.dong_du_an(phat=False)
        self.lenh("mo_du_an", duong_dan=str(self.da))
        b = self.bc()
        self.assertEqual(b["thu_ky"], "hong", "không đứng mãi ở chữ đang viết")
        self.assertEqual(b["muc"]["da_lam"], BC["da_lam"])

    def test_ke_hoach_cu_chua_co_bao_cao_van_nho_viet_duoc(self):
        self.duyet("Làm máy tính", "Lõi")
        self.xong(self.giao()["ma"])
        self.assertIsNone(self.bc())
        self.lenh("thu_ky_viet", moc=0)
        b = self.xong_viet()
        self.assertEqual((b["thu_ky"], b["ngan"]), ("xong", "Làm máy tính"))
        self.assertFalse(self.vp.xu_ly("thu_ky_viet", {"moc": 99})["ok"])

    def test_sua_nhanh_co_san_pham_khong_ton_luot(self):
        self.duyet("Làm máy tính", "Lõi")
        self.xong(self.giao()["ma"])
        self.vp.het_ke_hoach()
        v = self.giao(sua_nhanh=True)
        self.vp.db.sua("viec", "ma", v["ma"], {"trang_thai": "cho_duyet", "tep_doi": ["bia.png"]})
        self.vp._xong_viec(v["ma"], None, "xong")
        the, = self.the("bao_cao")
        self.assertEqual(([x["ten"] for x in the["san_pham"]], self.nhan), (["bia.png"], []))


if __name__ == "__main__":
    unittest.main()
