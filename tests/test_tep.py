"""Xem ảnh, video ngay trong chat và báo cáo; mở tệp, mở thư mục. Chỉ tệp trong dự án."""

import http.client
import json
import os
import subprocess
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

from test_luong import NenLuong, git
from test_van_phong_3d import chay_js
from vanphong import p_tep
from vanphong.git_viec import ngoai_pham_vi
from vanphong.nhieu_du_an import ToaNha

PNG = b"\x89PNG\r\n\x1a\n"


class Tep(NenLuong):
    def setUp(self):
        super().setUp()
        self.ra = self.da / "ra mat"
        self.ra.mkdir()
        (self.ra / "bia 1.png").write_bytes(PNG + b"bia")
        (self.ra / "cuoi.mp4").write_bytes(bytes(range(256)) * 10)
        (self.ra / "kich-ban.docx").write_bytes(b"PK")
        (self.ra / "app.exe").write_bytes(b"MZ")
        (self.da / "trang.html").write_text("<script>alert(1)</script>", "utf-8")

    def tep(self, duong):
        p = self.vp.tim_tep(duong)
        return p and p.relative_to(self.da.resolve()).as_posix()

    def tai(self, duong, them="", cookie="vanphong=ma", **dau):
        k = http.client.HTTPConnection("127.0.0.1", self.may.server_address[1], timeout=10)
        self.addCleanup(k.close)
        k.request("GET", f"/tep?d={quote(duong)}{them}", headers={"Cookie": cookie, **dau})
        r = k.getresponse()
        return r.status, dict(r.getheaders()), r.read()

    # ---------- tìm tệp ----------
    def test_nhan_moi_kieu_viet_duong_dan(self):
        for x in ("ra mat/bia 1.png", "ra mat\\bia 1.png", "`ra mat/bia 1.png`", str(self.ra / "bia 1.png"),
                  "file:///" + quote((self.ra / "bia 1.png").as_posix(), safe="/:"), "ra mat/bia 1.png:12", "ra mat/bia 1.png#L3"):
            self.assertEqual(self.tep(x), "ra mat/bia 1.png", x)
        self.assertEqual(self.tep("ra mat"), "ra mat")
        self.assertEqual(self.tep("."), ".")

    def test_tep_trong_thu_muc_viec_da_don_thi_lay_o_du_an_chinh(self):
        cu = self.da / ".van-phong-ai" / "viec" / "7" / "ra mat" / "cuoi.mp4"
        self.assertEqual(self.tep(str(cu)), "ra mat/cuoi.mp4")
        self.assertEqual(self.tep(".van-phong-ai/viec/7/ra mat/cuoi.mp4"), "ra mat/cuoi.mp4")
        cu.parent.mkdir(parents=True)
        cu.write_bytes(b"x")
        self.assertEqual(self.tep(str(cu)), ".van-phong-ai/viec/7/ra mat/cuoi.mp4", "việc đang làm thì xem bản của việc")

    def test_khong_ra_ngoai_du_an_va_khong_dung_so_sach_cua_app(self):
        (self.goc / "rieng.png").write_bytes(PNG)
        for x in ("", None, "khong-co.png", str(self.goc / "rieng.png"), "../rieng.png", ".git/config", ".git", ".van-phong-ai",
                  ".van-phong-ai/van-phong.db", "ra mat/../.git/config", "https://a.vn/x.png"):
            self.assertIsNone(self.tep(x), x)
        with mock.patch.object(Path, "resolve", side_effect=AssertionError("đụng tới máy lạ trong mạng")):
            self.assertIsNone(self.vp.tim_tep(r"\\may-la\chia-se\x.png"))
            self.assertIsNone(self.vp.tim_tep("//may-la/chia-se/x.png"))

    # ---------- đưa tệp ra giao diện ----------
    def test_phai_co_ma_moi_xem_duoc(self):
        self.assertEqual(self.tai("ra mat/cuoi.mp4", cookie="vanphong=bua")[0], 403)
        self.assertEqual(self.tai("khong-co.mp4")[0], 404)
        self.assertEqual(self.tai("ra mat")[0], 404)
        self.assertEqual(self.tai(".git/config")[0], 404)

    def test_video_tua_duoc(self):
        goc = (self.ra / "cuoi.mp4").read_bytes()
        ma, dau, b = self.tai("ra mat/cuoi.mp4", Range="bytes=100-199")
        self.assertEqual((ma, dau["Content-Type"], dau["Content-Range"], b), (206, "video/mp4", "bytes 100-199/2560", goc[100:200]))
        self.assertEqual(self.tai("ra mat/cuoi.mp4", Range="bytes=-60")[2], goc[-60:])
        self.assertEqual(self.tai("ra mat/cuoi.mp4", Range="bytes=9999-")[0], 416)
        with mock.patch.object(p_tep, "KHUC_XEM", 1000):
            ma, dau, b = self.tai("ra mat/cuoi.mp4", Range="bytes=0-")
            self.assertEqual((ma, dau["Content-Range"], b), (206, "bytes 0-999/2560", goc[:1000]), "mỗi lần một khúc, không giữ kết nối")

    def test_dien_thoai_lay_tung_khuc(self):
        goc, da = (self.ra / "cuoi.mp4").read_bytes(), b""
        with mock.patch.object(p_tep, "KHUC_TAI", 1000):
            for _ in range(3):
                ma, dau, b = self.tai("ra mat/cuoi.mp4", f"&tu={len(da)}")
                self.assertEqual((ma, dau["X-Tong"]), (200, "2560"))
                da += b
        self.assertEqual(da, goc)

    def test_trang_html_chi_tai_ve_khong_chay_trong_app(self):
        for ten in ("trang.html", "ra mat/kich-ban.docx"):
            _, dau, _ = self.tai(ten)
            self.assertEqual(dau["Content-Type"], "application/octet-stream")
            self.assertTrue(dau["Content-Disposition"].startswith("attachment"))

    # ---------- trong chat ----------
    def test_ai_nhac_anh_video_thi_hien_trong_tin(self):
        tin = lambda chu, nguoi="laptrinh1", **k: (self.vp.them_tin("tin", nguoi, chu, **k)["du_lieu"] or {}).get("tep")
        ds = tin(f"Xong: `ra mat/bia 1.png`, [phim]({(self.ra / 'cuoi.mp4').as_posix().replace(' ', '%20')}) và `tinh_toan.py`, https://a.vn/cuoi.mp4")
        self.assertEqual([(x["ten"], x["loai"], x["duong"]) for x in ds], [("bia 1.png", "anh", "ra mat/bia 1.png"), ("cuoi.mp4", "video", "ra mat/cuoi.mp4")])
        self.assertEqual((self.vp.thu_muc_anh() / ds[0]["tep"]).read_bytes(), PNG + b"bia", "giữ một bản, tệp gốc đổi hay mất vẫn xem lại được")
        self.assertEqual(ds[1]["co"], 2560)
        self.assertIsNone(tin("Xem `ra mat/bia 1.png`", nguoi="nguoi_dung"))
        self.assertIsNone(tin("Đã sửa `tinh_toan.py`"))
        self.assertIsNone(tin("Xong", du_lieu={"tep": "AI tự ghi bậy"}))
        with mock.patch.object(self.vp, "_chep_anh", side_effect=OSError("đĩa đầy")):
            self.assertIsNone(tin("Xem `ra mat/bia 1.png`"), "không chép được ảnh thì tin vẫn tới")

    # ---------- mở trên máy ----------
    def mo(self, duong, **k):
        with mock.patch.object(os, "startfile", create=True) as mo, mock.patch.object(subprocess, "Popen") as chay:
            kq = self.vp.xu_ly("mo_tep", {"duong": duong, **k})
        return kq, [Path(c.args[0]).name for c in mo.call_args_list], [c.args[0] for c in chay.call_args_list]

    def test_mo_tep_va_thu_muc(self):
        self.assertEqual(self.mo("ra mat/kich-ban.docx")[1:], (["kich-ban.docx"], []))
        self.assertEqual(self.mo("ra mat")[1:], (["ra mat"], []))
        self.assertEqual(self.mo("ra mat/cuoi.mp4", thu_muc=True)[1:], ([], [f'explorer /select,"{(self.ra / "cuoi.mp4").resolve()}"']))
        kq, mo, chay = self.mo("ra mat/app.exe")
        self.assertEqual((mo, len(chay), kq["ok"]), ([], 1, True), "tệp chạy được thì chỉ mở thư mục chứa nó")
        self.assertIn("không tự chạy", kq["chu"])
        kq, mo, chay = self.mo(str(self.goc / "cai-dat.json"))
        self.assertEqual((kq["ok"], mo, chay), (False, [], []))

    def test_xem_thu_muc_tren_dien_thoai(self):
        kq = self.lenh("xem_tep", duong="ra mat")
        self.assertEqual((kq["tep"]["loai"], [x["ten"] for x in kq["con"]]), ("thu_muc", ["app.exe", "bia 1.png", "cuoi.mp4", "kich-ban.docx"]))
        goc = [x["ten"] for x in self.lenh("xem_tep", duong=".")["con"]]
        self.assertEqual(goc[0], "ra mat", "thư mục đứng trước")
        self.assertFalse({".git", ".van-phong-ai"} & set(goc))
        self.assertEqual(self.lenh("xem_tep", duong="ra mat/cuoi.mp4")["tep"], {"duong": "ra mat/cuoi.mp4", "ten": "cuoi.mp4", "loai": "video", "co": 2560})

    # ---------- tên tệp trong chữ của AI bấm được ----------
    def test_ten_tep_trong_chu_thanh_nut_mo(self):
        chu = ("Xem `san-pham/phim.mp4`, `ra mat/bia 1.png`, [bìa](file:///C:/a%20b/bia.png), C:/x/y.pdf. Sửa `src/a.py:12`; chạy `python a.py`, "
               "`npm run build`, gọi `loi.xu_ly`, xem [trang](https://a.vn/b.png) **và `c.docx`**")
        ra = chay_js(self, Path(__file__).resolve().parent.parent / "giao_dien" / "js" / "tien-ich.js", f"""(() => {{
            const kq = [], di = (v) => Array.isArray(v) ? v.forEach(di) : v && v.type && (["button", "code"].includes(v.type) ? kq.push([v.type, v.props.children]) : di(v.props.children));
            di(m.chu_dep({json.dumps(chu)})); return kq; }})()""")
        self.assertEqual([t for k, t in ra if k == "button"], ["san-pham/phim.mp4", "ra mat/bia 1.png", "bìa", "C:/x/y.pdf", "src/a.py:12", "c.docx"])
        self.assertEqual([t for k, t in ra if k == "code"], ["python a.py", "npm run build", "loi.xu_ly"])

    # ---------- san-pham/ và dang-lam/ ----------
    def test_hai_thu_muc_luon_duoc_sua(self):
        self.assertEqual(ngoai_pham_vi(["san-pham/a.mp4", "dang-lam/canh/b.mp4", "x.py", "src/a.py", "src/san-pham/c.py"], ["src/a.py"]),
                         ["x.py", "src/san-pham/c.py"])

    # ---------- tệp git bỏ qua ----------
    def test_video_git_bo_qua_khong_mat_khi_don_thu_muc_viec(self):
        (self.da / ".gitignore").write_text("xuat/\nnode_modules/\n*.exe\n", "utf-8")
        (self.da / "xuat").mkdir()
        (self.da / "xuat" / "a.mp4").write_bytes(b"ban cua nguoi dung")
        git(self.da, "add", "-A")
        git(self.da, "commit", "-qm", "bo qua")
        self.giao()
        gop = self.cho(lambda: self.the("gop", viec=1), mo_ta="thẻ gộp")
        tm = Path(self.viec(1)["thu_muc"])
        for ten in ("xuat/a.mp4", "xuat/b c.mp4", "xuat/tam.log", "node_modules/x/logo.png", "san-pham/app.exe"):
            (tm / ten).parent.mkdir(parents=True, exist_ok=True)
            (tm / ten).write_bytes(b"cua viec")
        self.lenh("tra_loi_the", id=gop["id"], chon="dua_vao")
        self.cho(lambda: self.viec(1)["trang_thai"] == "xong", mo_ta="xong")
        self.assertEqual(sorted(p.name for p in (self.da / "xuat").iterdir()), ["a (việc 1).mp4", "a.mp4", "b c.mp4"])
        self.assertEqual((self.da / "xuat" / "a.mp4").read_bytes(), b"ban cua nguoi dung", "không đè tệp đang có")
        self.assertFalse((self.da / "node_modules").exists())
        self.assertLessEqual({"xuat/b c.mp4", "san-pham/app.exe"}, set(self.viec(1)["tep_doi"]))
        self.assertTrue((self.da / "san-pham" / "app.exe").is_file(), "sản phẩm thì loại tệp nào cũng giữ")


class TepNhieuDuAn(NenLuong):
    LOI = ToaNha

    def tearDown(self):
        self.vp.dong_du_an()
        self.vp = self.vp.sanh
        super().tearDown()

    def test_lay_tep_cua_du_an_dang_xem(self):
        self.assertEqual(self.vp.tim_tep("tinh_toan.py").name, "tinh_toan.py")


if __name__ == "__main__":
    unittest.main()
