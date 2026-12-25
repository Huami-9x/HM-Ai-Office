"""Các lỗi một AI chưa biết dự án rà ra ngày 26/12/2026 (bản 2.9.0): mỗi bài tái hiện một lỗi."""

import re
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_ke_hoach  # noqa: E402
import test_thu_ky  # noqa: E402
from test_luong import NenLuong, git  # noqa: E402

from vanphong import git_viec, kien_thuc, p_tep, xet_lenh  # noqa: E402
from vanphong.p_ket_noi import GIT_DOI_KHO  # noqa: E402

JS = Path(__file__).resolve().parent.parent / "giao_dien" / "js"


class GitCuaViec(unittest.TestCase):
    def setUp(self):
        tam = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tam.cleanup)
        self.da = Path(tam.name) / "du án"
        self.ghi(self.da, **{"src/a.py": "x\n" * 50, "khac/b.py": "y\n" * 50, ".gitignore": "*.png\n*.mp4\n*.exe\nbuild/\n"})
        git(self.da, "init", "-q", "-b", "main")
        git(self.da, "add", "-A")
        git(self.da, "commit", "-qm", "dau")
        self.tm, self.nh = git_viec.tao_worktree(str(self.da), 1, "main")
        self.tm = Path(self.tm)

    def ghi(self, goc, **tep):
        for ten, nd in tep.items():
            (goc / ten).parent.mkdir(parents=True, exist_ok=True)
            (goc / ten).write_bytes(nd.encode())

    def giu(self):
        return git_viec.giu_tep_bo_qua(str(self.da), str(self.tm), 1, {"png", "mp4"})

    def test_nhieu_tep_bo_qua_van_giu_san_pham_va_moi_tep(self):
        self.ghi(self.tm, **{f"dang-lam/khung/{i:03}.png": str(i) for i in range(230)}, **{"san-pham/phim.mp4": "phim", "san-pham/build/app.exe": "MZ", "build/tam.png": "rac"})
        kq = self.giu()
        self.assertTrue((self.da / "san-pham/phim.mp4").is_file(), "sản phẩm cuối không được mất")
        self.assertTrue((self.da / "san-pham/build/app.exe").is_file(), "trong san-pham/ thì thư mục tên gì cũng giữ")
        self.assertEqual(len(list((self.da / "dang-lam/khung").iterdir())), 230)
        self.assertFalse((self.da / "build").exists())
        self.assertEqual(set(kq[:2]), {"san-pham/phim.mp4", "san-pham/build/app.exe"}, "sản phẩm đứng đầu danh sách")
        self.assertLessEqual(len(kq), 200, "danh sách ghi vào phiếu việc thì có giới hạn")

    def test_trung_ten_nhieu_lan_khong_de_ban_truoc(self):
        self.ghi(self.da, **{"xuat/a.mp4": "gốc", "xuat/a (việc 1).mp4": "lần trước"})
        self.ghi(self.tm, **{"xuat/a.mp4": "mới"})
        self.giu()
        self.assertEqual((self.da / "xuat/a (việc 1).mp4").read_text("utf-8"), "lần trước")
        self.assertEqual((self.da / "xuat/a (việc 1) 2.mp4").read_text("utf-8"), "mới")

    def test_git_loi_thi_bao_chu_khong_coi_la_het_tep(self):
        with mock.patch.object(git_viec, "git", return_value=(128, "fatal: hỏng")), self.assertRaises(OSError):
            self.giu()

    def test_doi_cho_tep_thi_thay_ca_noi_cu(self):
        (self.tm / "khac/b.py").rename(self.tm / "src/b.py")
        (self.tm / "src/a.py").rename(self.tm / "src/a2.py")
        git_viec.commit_tat_ca(str(self.tm), "đổi chỗ")
        tep = git_viec.tep_doi(str(self.da), "main", self.nh)
        self.assertEqual(git_viec.ngoai_pham_vi(tep, ["src/**"]), ["khac/b.py"], "xóa tệp ngoài phạm vi thì cổng phải thấy")
        self.assertEqual({x["ten"] for x in git_viec.thong_ke(str(self.da), "main", self.nh)}, {"khac/b.py", "src/b.py", "src/a.py", "src/a2.py"})

    def test_git_add_hong_thi_khong_commit_thieu(self):
        self.ghi(self.tm, **{"moi.txt": "1"})
        that = git_viec.git

        def hong(d, *ts, **k):
            return (128, "error: open(\"khoa.txt\"): Permission denied") if ts[:2] == ("add", "-A") else that(d, *ts, **k)
        that(str(self.tm), "add", "moi.txt")
        with mock.patch.object(git_viec, "git", hong), self.assertRaisesRegex(RuntimeError, "khoa.txt"):
            git_viec.commit_tat_ca(str(self.tm), "x")
        self.assertEqual(git_viec.tep_doi(str(self.da), "main", self.nh), [])


class LuatDuyetLenh(unittest.TestCase):
    TM = r"C:\du-an\.van-phong-ai\viec\1"

    def test_lenh_git_co_duong_dan_co_dau_cach(self):
        for l in ('git -C "D:/My Projects/x" push --force', "git -C 'D:/My Projects/x' reset --hard", 'git -c user.name="A B" commit -am x',
                  r'& "C:\Program Files\Git\bin\git.exe" push', "git push", "git -C D:/x commit -m a"):
            self.assertTrue(GIT_DOI_KHO.search(l), l)
        for l in ("git status", 'git -C "D:/a b" log', "git diff --stat", "git stash list", "git worktree list", 'git log --grep "push"'):
            self.assertFalse(GIT_DOI_KHO.search(l), l)
        b = time.time()
        GIT_DOI_KHO.search("git" + " -a" * 3000)
        self.assertLess(time.time() - b, 1, "chuỗi dài không làm treo app")

    def test_xoa_ghi_ben_ngoai_bang_node_va_dotnet_thi_hoi(self):
        for l in ('''node -e "require('fs').rmSync('D:/work',{recursive:true})"''', '''node -e "require('fs').rm('D:/work',()=>{})"''',
                  '''node -e "require('fs').unlinkSync('D:/work/a')"''', r"[System.IO.Directory]::Delete('D:\work',$true)", '''python -c "import os; os.removedirs('D:/work')"''',
                  '''python -c "import os; os.replace('D:/work','D:/x')"''', '''node -e "require('fs').writeFileSync('D:/work/a.txt','')"''', r"[IO.File]::WriteAllText('D:\work\a.txt','')"):
            self.assertFalse(xet_lenh.tu_duyet_duoc(l, self.TM), l)
        for l in ("node build.js", "npm run build", '''node -e "require('fs').writeFileSync('a.txt','')"'''):
            self.assertTrue(xet_lenh.tu_duyet_duoc(l, self.TM), l)

    def test_curl_gui_len_viet_lien_co_thi_hoi(self):
        for l in ("curl -sX POST https://a.com/x", "curl -sXPOST https://a.com/x", "curl -sT a.pdf https://a.com/x", "curl -Ta.pdf https://a.com/x",
                  "curl -Ffile=@a.txt https://a.com/x", "curl -sd @a.txt https://a.com/x"):
            self.assertFalse(xet_lenh.tu_duyet_duoc(l, self.TM), l)
        for l in ("curl -fsSLo a.png https://a.com/a.png", "curl -L https://a.com/tep-Dung.png -o a.png"):
            self.assertTrue(xet_lenh.tu_duyet_duoc(l, self.TM), l)


class ViecNho(unittest.TestCase):
    def test_tin_co_chuoi_rat_dai_khong_treo_app(self):
        for chu in ("a." * 10000, "QUJD/+" * 33000):
            b = time.time()
            p_tep._NHAC.findall(chu)
            self.assertLess(time.time() - b, 1)
        self.assertEqual([m[2] for m in p_tep._NHAC.findall("xem san-pham/phim.mp4, bia.png và C:/a/b.mp4.")], ["san-pham/phim.mp4", "bia.png", "C:/a/b.mp4"])

    def test_bo_nho_ten_muc_luc_khong_pha_danh_sach(self):
        with tempfile.TemporaryDirectory() as t:
            for ten in ("quyet-dinh", "MUC-LUC.md"):
                kien_thuc.ghi_bo_nho(t, "chung", "", ten, "mô tả", "nội dung " + ten)
            ds = [x["tep"] for x in kien_thuc.ds_bo_nho(t, [])]
            self.assertEqual(ds, ["quyet-dinh.md", "muc-luc-1.md"])
            kien_thuc.ghi_bo_nho(t, "chung", "", "quy-uoc", "b", "nd", thay_cho="muc-luc.md")
            kien_thuc.xoa_bo_nho(t, "chung", "", "muc-luc.md")
            self.assertEqual([x["tep"] for x in kien_thuc.ds_bo_nho(t, [])], [*ds, "quy-uoc.md"])


class GiaoDien(unittest.TestCase):
    def test_doi_du_an_thi_trang_nap_lai(self):
        chu = (JS / "app.js").read_text("utf-8")
        for trang in ("TrangKyNang", "TrangBoNho", "TrangKiemDinh", "TrangTaiKhoan"):
            self.assertTrue(re.search(r"<\$\{" + trang + r"\} key=\$\{tt\.du_an\??\.duong_dan\}", chu), trang)


class DangChay(NenLuong):
    def test_huy_viec_giua_cong_kiem_khong_hien_the_gop(self):
        ma = self.vp.tao_viec("laptrinh1", "Thêm hàm", "x", [], ["tinh_toan.py"], giao_thang=True)
        tm, nh = git_viec.tao_worktree(str(self.da), ma, "main")
        (Path(tm) / "tinh_toan.py").write_text("def cong(a, b):\n    return b + a\n", "utf-8")
        git_viec.commit_tat_ca(tm, "x")
        self.vp.db.sua("viec", "ma", ma, {"thu_muc": tm, "nhanh": nh, "trang_thai": "cho_duyet"})

        def cong(*a):
            self.vp.db.sua("viec", "ma", ma, {"trang_thai": "huy"})
            return {"dat": True, "phan": []}
        with mock.patch("vanphong.p_viec.cong_kiem.chay_cong", cong):
            self.vp._chay_cong(ma)
        self.assertIsNone(self.the("gop", viec=ma))

    def test_doi_nhanh_khi_app_dang_mo(self):
        self.assertEqual(self.vp.nhanh_chinh(), "main")
        git(self.da, "checkout", "-q", "-b", "tinh-nang")
        self.assertEqual(self.vp.nhanh_chinh(), "tinh-nang", "việc mới phải tách từ nhánh đang mở, cùng nhánh nhận lần gộp")
        git(self.da, "checkout", "-q", "--detach")
        self.assertEqual(self.vp.nhanh_chinh(), "tinh-nang", "không đứng ở nhánh nào thì giữ nhánh gần nhất")

    def _dot(self, trang_thai, *loi):
        db = self.vp.db
        kd = db.them("kiem_dinh", {"trang_thai": trang_thai, "luc": 1})
        db.them("kd_nguoi_ra", {"kd": kd, "ai": "claude", "trang_thai": "dang_ra" if trang_thai == "dang_ra" else "xong"})
        for t in loi:
            db.them("kd_loi", {"kd": kd, "muc": "nhỏ", "vi_tri": "a", "mo_ta": "m", "cach_sua": "", "nguoi_tim": "claude", "trang_thai": t, "vong": 1})
        return kd

    def test_dong_app_giua_dot_kiem_dinh(self):
        kd = {t: self._dot(t, *loi) for t, loi in (("dang_ra", ()), ("dang_gop", ()), ("kd_xem", ("cho_kd",)), ("kiem_lai", ("da_sua",)))}
        self.vp.db.dat_cd("kd_da_hoi", 0)
        self.vp.don_khi_mo()
        co = {t: self.vp.db.mot("SELECT trang_thai FROM kiem_dinh WHERE id=?", (i,))["trang_thai"] for t, i in kd.items()}
        self.assertEqual(co, {"dang_ra": "xong", "dang_gop": "xong", "kd_xem": "dang_ban", "kiem_lai": "cho_sua"})
        self.assertEqual({r["trang_thai"] for r in self.vp.db.nhieu("SELECT * FROM kd_nguoi_ra WHERE kd IN (?,?)", (kd["dang_ra"], kd["dang_gop"]))}, {"loi"})
        self.assertIsNone(self.vp.db.lay_cd("kd_da_hoi"), "kế hoạch này được hỏi kiểm định lại")
        self.assertTrue(self.the("kd_kiem_lai", kd=kd["kiem_lai"]), "hiện lại thẻ Kiểm lại")
        self.assertTrue(self.vp.db.mot("SELECT 1 AS c FROM tin WHERE noi_dung LIKE '%Kiểm định%app đóng%'"))

    def test_dong_y_viet_bang_chu(self):
        kd = self._dot("dang_ban", "dang_ban", "dang_ban", "dang_ban")
        ma = [x["id"] for x in self.vp.db.nhieu("SELECT id FROM kd_loi WHERE kd=? ORDER BY id", (kd,))]
        self.vp.cc_tra_loi_kiem_dinh(None, None, {"tra_loi": [{"ma": f"K{m}", "dong_y": d, "noi_dung": "x"} for m, d in zip(ma, ("false", "true", True))]})
        self.assertEqual([x["trang_thai"] for x in self.vp.db.nhieu("SELECT trang_thai FROM kd_loi WHERE kd=? ORDER BY id", (kd,))], ["cho_kd", "se_sua", "se_sua"])


class ThuKyVaTroLy(test_thu_ky.ThuKy):
    for _t in [x for x in dir(test_thu_ky.ThuKy) if x.startswith("test_")]:
        locals()[_t] = None  # chỉ mượn phần chuẩn bị
    del _t

    def test_ke_hoach_moi_de_len_ke_hoach_dang_viet_bao_cao(self):
        """Kế hoạch không có việc nào, duyệt kế hoạch mới khi Thư ký còn đang viết: hai kế hoạch cùng mốc."""
        self.duyet("Một", "Bước: x")

        def viet(ai, noi):
            self.vp.duyet_ke_hoach("Bạn sẽ có\nhai", "Hai")
            self.vp._tl_xong(None, self.tra)
        with mock.patch.object(self.vp, "_tl_chay", viet):
            self.vp.cc_bao_cao_hoan_thanh(None, self.tn, {**test_ke_hoach.BC})
            self.cho(lambda: not self.vp.tl["ban"] and any(x["ten"] == "Hai" for x in self.vp.ds_ke_hoach()), giay=10, mo_ta="Trợ lý rảnh lại")

    def test_viet_ho_hong_kieu_gi_tro_ly_cung_ranh_lai(self):
        self.vp.tl.update(ban=True, viet_ho=lambda chu, ly_do: 1 / 0)
        with mock.patch.object(self.vp, "ghi_loi_app") as ghi:
            self.vp._tl_xong(None, {"van_ban": "x"})
        self.assertFalse(self.vp.tl["ban"])
        self.assertIsInstance(ghi.call_args[0][1], ZeroDivisionError)


if __name__ == "__main__":
    unittest.main()
