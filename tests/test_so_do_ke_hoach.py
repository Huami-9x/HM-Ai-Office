"""Danh sách việc khai trong kế hoạch: kiểm, chia đều, gợi ý thêm người (tài liệu tổng hợp mục 7)."""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_luong import NenLuong  # noqa: E402

from vanphong.du_an import LoiDuAn  # noqa: E402
from vanphong.tim_lenh import ThieuPhanMem  # noqa: E402

CAI = "winget install --id Gyan.FFmpeg -e"


def viec(ten, nguoi="laptrinh1", pv=None, gd=1, doi=()):
    return {"ten": ten, "nguoi": nguoi, "giai_doan": gd, "doi": list(doi), "pham_vi": pv or [f"src/{ten}/**"]}


class SoDoKeHoach(NenLuong):
    def setUp(self):
        super().setUp()
        del self.vp.ke_hoach_da_duyet
        self.tn, self.hang = self.vp.truong_nhom(), []
        self.vp.phan_viec = lambda: None
        self.vp.xep_hang = lambda ma, viec, noi, **k: self.hang.append(noi)

    def trinh(self, *ds, **them):
        self.vp.cc_trinh_ke_hoach(None, self.tn, {"tieu_de": "Shop", "ban_se_co": "trang bán hàng", "cac_buoc": ["Lõi: a", "Vỏ: b"], "viec": list(ds), **them})
        return self.the_kh()

    def the_kh(self):
        return next(x for x in self.vp.ds_the() if x["loai"] == "duyet_ke_hoach")

    def them(self, ten, vai="Lập trình", ai="antigravity"):
        return self.lenh("them_thanh_vien", ten=ten, vai=vai, ai=ai)["ma"]

    def loi(self, chu, *ds):
        with self.assertRaises(LoiDuAn) as e:
            self.trinh(*ds)
        self.assertIn(chu, str(e.exception))

    def test_the_co_danh_sach_viec(self):
        hai = self.them("Lập trình 2")
        t = self.trinh(viec("hang"), viec("gio", hai), viec("don", doi=[1, 2]), viec("bao-cao", hai, gd=2))
        self.assertEqual([(v["ma"], v["nguoi"], v["bi_chan_boi"], v["cho"]) for v in t["viec"]],
                         [(1, "laptrinh1", [], "làm ngay"), (2, hai, [], "làm ngay"), (3, "laptrinh1", [1, 2], "đợi việc 1, 2"),
                          (4, hai, [], "đợi xong giai đoạn trước")])
        self.assertEqual(t["thieu"], [])
        t = self.trinh(viec("a"), {**viec("b"), "doi": ["#1"], "pham_vi": "src/b.py, src/c.py"})
        self.assertEqual((t["viec"][1]["bi_chan_boi"], t["viec"][1]["pham_vi"]), ([1], ["src/b.py", "src/c.py"]))

    CAN = {"can_trinh_duyet": [{"nguoi": "laptrinh1", "de_lam_gi": "tạo ảnh"}],
           "can_phan_mem": [{"ten": "FFmpeg", "lenh_goi": "khong-co-that", "lenh_cai": CAI, "de_lam_gi": "ghép video"},
                            {"ten": "Git", "lenh_goi": "git", "lenh_cai": "winget install Git.Git", "de_lam_gi": "lưu mốc"}]}

    def tra(self, the, cai=None, **d):
        with mock.patch("vanphong.p_doi.chrome_rieng.MAY.cai", side_effect=cai) as goi:
            kq = self.vp.xu_ly("tra_loi_the", {"id": the["id"], "chon": "cho_phep", **d})
        return kq, goi.call_count

    def chay(self, lenh, ma="laptrinh1", chi_hoi=0):
        kn = type("K", (), {"ma_tv": ma, "ma_viec": 0, "cwd": str(self.da), "bi_dung": False, "da_dung": False, "khoa": "k", "chi_hoi": chi_hoi,
                            "bat_dau_duyet": lambda s: None, "het_duyet": lambda s: None})()
        self.vp._hoi_the = lambda *a, **k: ("hoi", "")
        return [self.vp._quyet_quyen(kn, x)[0] for x in (
            {"loai": "claude", "ten": "Bash", "dau_vao": {"command": lenh}},
            {"loai": "acp", "kind": "execute", "chi_tiet": lenh, "tc": {"rawInput": {"CommandLine": lenh}}})]

    def test_can_dung_duyet_mot_lan_thi_bat_trinh_duyet_va_cho_cai(self):
        t = self.trinh(viec("a"), **self.CAN)
        self.assertEqual([(x["loai"], x["ten"], x["co"]) for x in t["can_dung"]],
                         [("trinh_duyet", "Lập trình 1", False), ("phan_mem", "FFmpeg", False), ("phan_mem", "Git", True)])
        self.assertIn(CAI, t["chi_tiet"], "người phản biện và Trợ lý cũng phải đọc được")
        self.assertEqual(self.chay(CAI), ["hoi", "hoi"], "chưa duyệt thì vẫn hỏi")
        kq, so = self.tra(t)
        self.assertTrue(kq["ok"], kq)
        self.assertEqual((so, bool(self.vp.tv("laptrinh1")["dung_chrome"])), (1, True))
        self.assertEqual(self.chay(CAI + " --silent"), ["cho_phep", "cho_phep"])
        for l in ("winget install Gyan.FFmpeg.Essentials", "winget install Git.Git", CAI + "; python a.py", "pip install Gyan.FFmpeg"):
            self.assertEqual(self.chay(l), ["hoi", "hoi"], l)
        self.assertNotIn("cho_phep", self.chay(CAI, chi_hoi=1), "lượt chỉ hỏi thì không cài gì")
        self.assertIn(CAI, self.hang[-1])

    def test_bo_tick_thi_khong_bat_khong_cho_cai(self):
        kq, so = self.tra(self.trinh(viec("a"), **self.CAN), bo_can=[0, 1])
        self.assertTrue(kq["ok"], kq)
        self.assertEqual((so, bool(self.vp.tv("laptrinh1")["dung_chrome"]), self.chay(CAI)), (0, False, ["hoi", "hoi"]))
        self.assertIn("không cho", self.hang[-1])

    def test_ke_hoach_moi_thi_lenh_cai_cu_het_hieu_luc(self):
        self.tra(self.trinh(viec("a"), **self.CAN))
        self.tra(self.trinh(viec("a")))
        self.assertEqual(self.chay(CAI), ["hoi", "hoi"])

    def test_chua_bat_duoc_trinh_duyet_thi_ke_hoach_van_cho_duyet(self):
        kq, _ = self.tra(self.trinh(viec("a"), **self.CAN), cai=ThieuPhanMem("node"))
        self.assertEqual((kq["ok"], kq["thieu"]["ma"]), (False, "node"), "giao diện hiện hộp cài thêm rồi gửi lại")
        self.assertEqual((self.the_kh()["ngan"], self.chay(CAI)), ("Kế hoạch: Shop", ["hoi", "hoi"]))
        self.assertFalse(self.vp.ke_hoach_da_duyet())

    def test_can_dung_khai_sai_thi_tu_choi(self):
        for chu, them in (("Không có nhân viên mã ma-la", {"can_trinh_duyet": [{"nguoi": "ma-la"}]}),
                          ("Không có nhân viên mã truong_nhom", {"can_trinh_duyet": [{"nguoi": "truong_nhom"}]}),
                          ("winget, npm hoặc pip", {"can_phan_mem": [{"ten": "A", "lenh_goi": "khong-co-that", "lenh_cai": "curl -o a.exe https://a.com"}]})):
            with self.assertRaises(LoiDuAn) as e:
                self.trinh(viec("a"), **them)
            self.assertIn(chu, str(e.exception))
        t = self.trinh(viec("a"), can_phan_mem=[{"ten": "A", "lenh_goi": "khong-co-that", "lenh_cai": "", "de_lam_gi": "x"}])
        self.assertEqual(t["can_dung"][0]["lenh_cai"], "", "không có trong kho thì chỉ báo cho người dùng biết")

    def test_khong_khai_viec_thi_the_chi_co_chu(self):
        self.assertNotIn("viec", self.trinh())

    def test_khai_sai_thi_tu_choi(self):
        self.loi("Không có nhân viên mã ma-la", viec("a", "ma-la"))
        self.loi("Không có nhân viên mã truong_nhom", viec("a", "truong_nhom"))
        self.loi("Việc 1 (a) chưa có pham_vi", {**viec("a"), "pham_vi": []})
        self.loi("viec phải là danh sách", "a: laptrinh1")
        self.loi("Việc 1 (a) đợi việc 7", viec("a", doi=[7]))
        self.loi("giai đoạn 3", viec("a", gd=3))
        self.loi("đợi vòng nhau", viec("a", doi=[2]), viec("b", doi=[1]))
        self.loi("đợi vòng nhau", viec("a", doi=[2]), viec("b", gd=2))  # việc giai đoạn sau đợi cả giai đoạn trước
        hai = self.them("Lập trình 2")
        self.loi("trùng tệp", viec("a", pv=["src/**"]), viec("b", hai, pv=["src/b.py"]))
        self.assertFalse(any(x["loai"] == "duyet_ke_hoach" for x in self.vp.ds_the()))
        self.trinh(viec("a", pv=["src/**"]), viec("b", hai, pv=["src/b.py"], doi=[1]))  # làm lần lượt thì được
        self.trinh(viec("a", pv=["src/**"]), viec("b", hai, pv=["src/b.py"], gd=2))
        thu = self.them("Người thử", "Kiểm thử", "codex")
        self.loi("phải độc lập", viec("a", thu))
        self.trinh(viec("a"), viec("b", hai), viec("bai-thu", thu, pv=["tests/**"]))

    def test_nguoi_cung_vai_dang_trong_thi_phai_chia_lai(self):
        self.them("Lập trình 2")
        self.loi("Lập trình 2 đang trống", viec("a"), viec("b"))
        self.trinh(viec("a"), viec("b", doi=[1]))  # hai việc nối tiếp thì một người làm là đúng
        self.them("Vẽ", "Thiết kế")
        self.trinh(viec("a"), viec("b", "laptrinh2"), viec("c"))  # khác vai thì không bắt chia

    def test_thieu_nguoi_thi_goi_y_bam_moi_them(self):
        t = self.trinh(viec("a"), viec("b"), viec("c"), viec("d", doi=[1]), viec("e", doi=[2]))
        self.assertEqual([(x["nguoi"], x["viec"], x["so"], x["ai"]) for x in t["thieu"]], [("laptrinh1", 3, 2, "antigravity")])
        so = len(self.vp.ds_tv())
        self.lenh("kh_them_nguoi", id=t["id"], nguoi="laptrinh1")
        self.assertEqual(len(self.vp.ds_tv()), so + 1)
        moi = self.vp.ds_tv()[-1]
        self.assertEqual((moi["ten"], moi["vai"], moi["ai"]), ("Lập trình 2", "Lập trình", "antigravity"))
        t = self.the_kh()
        self.assertEqual(([v["nguoi"] for v in t["viec"]], t["thieu"][0]["so"]), (["laptrinh1", "laptrinh2", "laptrinh1", "laptrinh1", "laptrinh2"], 1))
        self.lenh("kh_them_nguoi", id=t["id"], nguoi="laptrinh1", ai="codex")
        t = self.the_kh()
        self.assertEqual(([v["nguoi"] for v in t["viec"]][:3], t["thieu"]), (["laptrinh1", "laptrinh2", "laptrinh3"], []))
        self.assertEqual(self.vp.tv("laptrinh3")["ai"], "codex")
        self.assertFalse(self.vp.xu_ly("kh_them_nguoi", {"id": t["id"], "nguoi": "laptrinh1"})["ok"], "đủ người rồi thì thôi")
        self.lenh("tra_loi_the", id=t["id"], chon="cho_phep")
        self.assertIn("2. b | Lập trình 2 (laptrinh2) | giai đoạn 1 | làm ngay | src/b/**", self.hang[-1])

    def test_ai_gan_het_luot_thi_goi_y_ai_khac_khong_phai_deepseek(self):
        self.vp.db.dat_cd("ai_dung", ["claude", "antigravity", "codex", "deepseek"])
        that = self.vp.so_luot.lay
        self.vp.so_luot.lay = lambda k: {**that(k), "muc": "vang"} if k.startswith("antigravity") else that(k)
        self.addCleanup(delattr, self.vp.so_luot, "lay")
        self.assertIn(self.trinh(viec("a"), viec("b"))["thieu"][0]["ai"], ("claude", "codex"))

    def test_nguoi_phan_bien_thay_cach_chia_viec(self):
        self.vp.db.dat_cd("phan_bien_ke_hoach", True)
        goi, dap = [], ["- [nên sửa] Việc b | đợi không cần | bỏ đợi", "- RÚT K1 | ổn"]
        self.vp._nen = lambda ham, *a, **k: ham(*a)
        self.vp._mot_luot = lambda ai, cwd, ld, tin, *a, **k: (goi.append(tin), {"van_ban": dap.pop(0)})[1]
        with self.assertRaises(StopIteration):
            self.trinh(viec("a"), viec("b", doi=[1]))
        self.assertIn("2. b | Lập trình 1 (laptrinh1) | giai đoạn 1 | đợi việc 1", goi[0])
        t = self.trinh(viec("a"), viec("b"), tra_loi_phan_bien=[{"ma": "K1", "quyet_dinh": "sua", "ly_do": "đã bỏ"}])
        self.assertIn("2. b | Lập trình 1 (laptrinh1) | giai đoạn 1 | làm ngay", goi[1])
        self.assertEqual((len(t["viec"]), t["thieu"][0]["so"]), (2, 1))


if __name__ == "__main__":
    unittest.main()
