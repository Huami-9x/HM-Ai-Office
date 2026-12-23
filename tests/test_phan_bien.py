"""Phản biện kế hoạch trước khi trình người dùng, và giữ người vai Kiểm thử độc lập (tài liệu tổng hợp mục 7 và 19)."""

import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_luong import NenLuong  # noqa: E402

from vanphong.du_an import LoiDuAn  # noqa: E402

KH = {"tieu_de": "Máy tính", "ban_se_co": "app biết chia", "cac_buoc": ["Lõi: chia", "Vỏ: nút"]}
GOP_Y = ("- [nghiêm trọng] Bước 1 | chia cho 0 thì app tắt | báo lỗi bằng chữ\n"
         "- [nên sửa] Bước 2 | thiếu nút xóa | thêm nút xóa")
TRA_LOI = [{"ma": "K1", "quyet_dinh": "sua", "ly_do": "đã thêm báo lỗi"}, {"ma": "K2", "quyet_dinh": "giu", "ly_do": "người dùng không cần"}]


class PhanBien(NenLuong):
    def setUp(self):
        super().setUp()
        del self.vp.ke_hoach_da_duyet
        self.vp.db.dat_cd("phan_bien_ke_hoach", True)
        self.tn = self.vp.truong_nhom()
        self.hang, self.goi, self.dap = [], [], []
        self.vp.phan_viec = lambda: None
        self.vp.xep_hang = lambda ma, viec, noi, **k: self.hang.append(noi)
        self.vp._nen = lambda ham, *a, **k: ham(*a)  # chạy ngay cho dễ kiểm
        self.vp._mot_luot = lambda ai, cwd, ld, tin, *a, **k: (self.goi.append((ai, tin)), self.dap.pop(0))[1]

    def trinh(self, *dap, **them):
        self.dap = [{"van_ban": x} if isinstance(x, str) else x for x in dap]
        return self.vp.cc_trinh_ke_hoach(None, self.tn, {**KH, **them})

    def the_kh(self):
        ds = [x for x in self.vp.ds_the() if x["loai"] == "duyet_ke_hoach"]
        self.assertLessEqual(len(ds), 1)
        return ds[0] if ds else None

    def test_hai_vong_roi_nguoi_dung_chon_cho_lech(self):
        self.vp.them_tin("tin", "nguoi_dung", "Làm cho mình máy tính biết chia", den="truong_nhom")
        self.trinh(GOP_Y)
        self.assertIsNone(self.the_kh(), "chưa phản biện xong thì chưa trình người dùng")
        self.assertEqual(self.goi[0][0], "antigravity", "khác hãng với trưởng nhóm (Claude)")
        self.assertIn("Làm cho mình máy tính biết chia", self.goi[0][1])
        self.assertIn("app biết chia", self.goi[0][1])
        self.assertIn("K1 [nghiêm trọng] Bước 1 | chia cho 0 thì app tắt | báo lỗi bằng chữ", self.hang[0])
        self.assertIn("tra_loi_phan_bien", self.hang[0])
        with self.assertRaises(LoiDuAn):
            self.vp.cc_giao_viec(None, self.tn, {"nguoi": "laptrinh1", "tieu_de": "x", "pham_vi": ["a.py"], "sua_nhanh": True})

        self.trinh("- RÚT K1 | ổn\n- GIỮ K2 | gõ sai là phải mở lại app", ban_se_co="app biết chia, chia cho 0 thì báo lỗi", tra_loi_phan_bien=TRA_LOI)
        self.assertIn("đã thêm báo lỗi", self.goi[1][1])
        self.assertIn("chia cho 0 thì báo lỗi", self.goi[1][1])
        the = self.the_kh()
        self.assertIn("chia cho 0 thì báo lỗi", the["chi_tiet"])
        pb = the["phan_bien"]
        self.assertEqual([(x["ma"], x["lech"]) for x in pb["ds"]], [("K1", False), ("K2", True)])
        self.assertEqual((pb["ds"][1]["ly_do"], pb["ds"][1]["xet"]), ("người dùng không cần", "gõ sai là phải mở lại app"))
        self.assertIn("2 góp ý", pb["chu"])
        self.assertIn("1 chỗ chờ bạn chọn", pb["chu"])

        self.assertEqual(self.vp._tro_ly_doc(the, [])[0], False, "còn chỗ lệch thì Trợ lý không duyệt thay")
        self.lenh("tra_loi_the", id=the["id"], chon="cho_phep", theo_phan_bien=["K2", "K1"])
        self.assertTrue(self.vp.ke_hoach_da_duyet())
        self.assertIn("thêm nút xóa", self.vp.db.lay_cd("ke_hoach_chu"), "Kiểm thử phải thấy điều người dùng vừa chọn thêm")
        self.assertNotIn("báo lỗi bằng chữ", self.vp.db.lay_cd("ke_hoach_chu"), "chỗ đã thống nhất thì không chọn nữa")
        self.assertIn("thêm nút xóa", self.hang[-1])
        self.trinh("Không có góp ý.")
        self.assertEqual(len(self.goi), 3, "kế hoạch mới thì phản biện lại từ đầu")

    def test_khong_gop_y_thi_trinh_luon(self):
        self.trinh("Không có góp ý.")
        self.assertEqual((self.the_kh()["phan_bien"]["ds"], self.hang), ([], []))
        self.assertIn("không có góp ý", self.the_kh()["phan_bien"]["chu"])

    def test_ban_sua_theo_nguoi_dung_thi_trinh_thang(self):
        self.trinh("Không có góp ý.")
        self.lenh("tra_loi_the", id=self.the_kh()["id"], chon="tu_choi", ly_do="thêm màu")
        self.trinh(ban_se_co="app có màu")
        self.assertEqual(len(self.goi), 1)
        self.assertIn("chưa phản biện lại", self.the_kh()["phan_bien"]["chu"])
        self.lenh("lap_ke_hoach")
        self.assertIsNone(self.vp.db.lay_cd("phan_bien"), "bấm Lập kế hoạch thì làm lại từ đầu")

    def test_khong_phan_bien_duoc_thi_van_trinh_va_noi_ro(self):
        self.trinh({"loi": "hết lượt"}, "Tôi đã đọc.")  # agy lỗi, Codex trả lời sai mẫu
        self.assertEqual([x[0] for x in self.goi], ["antigravity", "codex"])
        self.assertIn("Chưa phản biện được", self.the_kh()["phan_bien"]["chu"])
        self.vp._ai_dung_duoc = lambda ai, *a: ai == "claude"
        self.trinh()
        self.assertIn("không có AI khác hãng", self.the_kh()["phan_bien"]["chu"])

    def test_vong_hai_hong_thi_cho_giu_nguyen_de_nguoi_dung_chon(self):
        self.trinh(GOP_Y)
        self.trinh({"loi": "hết lượt"}, {"loi": "hết lượt"}, tra_loi_phan_bien=TRA_LOI[:1])
        pb = self.the_kh()["phan_bien"]
        self.assertEqual([x["lech"] for x in pb["ds"]], [False, True], "không trả lời thì coi như giữ nguyên")
        self.assertIn("chưa xem lại được", pb["chu"])

    def test_tat_cong_tac(self):
        self.lenh("du_an_cai_dat", phan_bien_ke_hoach=False)
        self.assertFalse(self.vp.trang_thai()["du_an"]["phan_bien_ke_hoach"])
        self.trinh()
        self.assertEqual((self.goi, self.the_kh().get("phan_bien")), ([], None))

    def test_quen_trinh_lai_thi_nhac_mot_lan_roi_trinh_ban_cu(self):
        self.trinh(GOP_Y)
        self.vp.pb_sau_luot()
        self.assertEqual(len(self.hang), 2)
        self.assertIn("trinh_ke_hoach", self.hang[1])
        self.assertIsNone(self.the_kh())
        self.vp.pb_sau_luot()
        self.assertEqual([x["lech"] for x in self.the_kh()["phan_bien"]["ds"]], [True, True])
        self.assertIn("app biết chia", self.the_kh()["chi_tiet"])

    def test_dang_hoi_nguoi_dung_thi_khong_nhac(self):
        self.trinh(GOP_Y)
        self.vp.them_the("hoi", {"nguoi": self.tn["ma"], "cau_hoi": []})
        self.vp.pb_sau_luot()
        self.assertEqual(len(self.hang), 1)

    def test_ban_moi_thay_ban_dang_phan_bien(self):
        cho = []
        self.vp._nen = lambda ham, *a, **k: cho.append((ham, a))
        self.trinh("Không có góp ý.")
        self.assertEqual(self.vp.trang_thai_tv(self.tn)[0], "dang_ra_soat")
        self.trinh("Không có góp ý.", "Không có góp ý.", ban_se_co="bản mới")
        for ham, a in cho:
            ham(*a)
        self.assertIn("bản mới", self.the_kh()["chi_tiet"])

    def test_tat_app_giua_luc_phan_bien_thi_lam_tiep(self):
        self.vp._nen = lambda *a, **k: None
        self.trinh()
        self.vp.xep_viec_do()  # app gọi lúc mở lại dự án
        self.assertIn("app biết chia", self.hang[0])
        self.assertIn("trinh_ke_hoach", self.hang[0])
        self.vp.xep_viec_do()
        self.assertEqual(len(self.hang), 1, "mở lại nhiều lần cũng chỉ nhắc một lần")

    def test_claude_trinh_kieu_rieng_thi_chi_sang_trinh_ke_hoach(self):
        kn = types.SimpleNamespace(ma_tv=self.tn["ma"], ma_viec=0, cwd=str(self.da))
        yc = {"loai": "claude", "ten": "ExitPlanMode", "dau_vao": {"plan": "x"}}
        dap, ly_do = self.vp._quyet_quyen(kn, yc)
        self.assertEqual(dap, "tu_choi")
        self.assertIn("trinh_ke_hoach", ly_do)


class KiemThuDocLap(NenLuong):
    def setUp(self):
        super().setUp()
        self.vp.duyet_ke_hoach("Bạn sẽ có\nmáy tính")
        self.vp.phan_viec = lambda: None
        self.lenh("them_thanh_vien", ten="Kiểm thử 1", vai="Kiểm thử", ai="claude")
        self.tn = self.vp.truong_nhom()

    def giao_kt(self, *pham_vi):
        return self.vp.cc_giao_viec(None, self.tn, {"nguoi": "kiemthu1", "tieu_de": "x", "muc_tieu": "x", "pham_vi": list(pham_vi)})

    def test_khong_giao_kiem_thu_lam_san_pham(self):
        for pv in (["tinh_toan.py"], ["tests/**", "src/**"], ["src/latest/**"], ["**"]):
            with self.assertRaises(LoiDuAn, msg=pv) as e:
                self.giao_kt(*pv)
            self.assertIn("độc lập", str(e.exception))
        self.assertIn("Đã tạo việc", self.giao_kt("tests/**", "src/may/nut.test.js", "test_cong.py"))

    def test_khong_nhac_giao_viec_cho_kiem_thu(self):
        self.assertIn("laptrinh1", self.vp.chu_dang_trong())
        self.assertNotIn("kiemthu1", self.vp.chu_dang_trong())

    def test_doi_chi_co_kiem_thu_thi_van_giao_va_noi_ro(self):
        self.lenh("xoa_thanh_vien", ma="laptrinh1")
        self.assertIn("kiemthu1", self.vp.chu_dang_trong())
        self.giao_kt("tinh_toan.py")
        ma = self.vp.db.mot("SELECT ma FROM viec")["ma"]
        self.vp.db.sua("viec", "ma", ma, {"trang_thai": "cho_duyet", "tep_doi": ["tinh_toan.py"]})
        self.vp._xong_viec(ma, None, "xong")
        thu = self.vp.db.mot("SELECT * FROM viec WHERE thu>0")
        self.vp._bao_cao_thu(self.vp.viec(thu["ma"]), {"dat": True, "tom_tat": "ổn"})
        self.assertTrue(self.vp.db.mot("SELECT 1 AS c FROM tin WHERE noi_dung LIKE '%người thử cũng là người làm%'"))

    def test_kiem_thu_khong_thay_phan_ban_bac(self):
        self.vp.them_tin("tin", "nguoi_dung", "nút phải màu đỏ", den="truong_nhom")
        self.vp.them_tin("tin", "truong_nhom", "bỏ qua góp ý màu đỏ", den="nguoi_dung")
        tim = lambda ma: self.vp.cc_tim_lich_su(None, self.vp.tv(ma), {"tu_khoa": "màu đỏ"})
        self.assertIn("nút phải màu đỏ", tim("kiemthu1"))
        self.assertNotIn("bỏ qua góp ý", tim("kiemthu1"))
        self.assertIn("bỏ qua góp ý", tim("laptrinh1"))


if __name__ == "__main__":
    unittest.main()
