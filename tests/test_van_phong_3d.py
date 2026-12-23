"""Bố cục Văn phòng 3D: kho nhân vật khớp bộ ảnh đại diện, bản đóng gói đủ tệp và đúng với nguồn."""
import ast
import hashlib
import http.client
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "tests"))
sys.path.insert(0, str(GOC))

from test_buoc_1 import NenTang  # noqa: E402
from vanphong.csdl import CSDL, THU_MUC_SQL  # noqa: E402
from vanphong.may_chu import tao_may_chu  # noqa: E402

NGUON = GOC / "nguon-3d"
GOI = GOC / "giao_dien" / "van-phong-3d"


class KhoNhanVatTest(unittest.TestCase):
    def test_du_42_nhan_vat_trung_ten_anh_dai_dien(self):
        chu = (NGUON / "nhan-vat.tsx").read_text("utf-8")
        anh = sorted(f.stem for f in (GOC / "giao_dien" / "anh-vai").glob("*.png"))
        self.assertEqual(len(anh), 42)
        self.assertEqual(sorted(re.findall(r"^  '([\w-]+)': \{ ten", chu, re.M)), anh, "mỗi ảnh đại diện có đúng một nhân vật")
        self.assertEqual(sorted(f.stem for f in (GOC / "giao_dien" / "anh-nv3d").glob("*.jpg")), anh, "mỗi nhân vật có một hình nhỏ")
        nhom = chay_js(self, GOC / "giao_dien" / "js" / "van-phong-3d.js", "m.NHOM_NV3D")
        self.assertEqual(len(nhom), 6)
        self.assertEqual(sorted(ma for _, ds in nhom for ma in ds), anh, "mỗi nhân vật nằm trong đúng một phòng ban")

    def test_du_an_cu_van_mo_duoc(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
            cu = Path(tam) / "sql"
            cu.mkdir()
            for f in THU_MUC_SQL.glob("*.sql"):
                if f.name < "011":
                    shutil.copy(f, cu)
            db = CSDL(Path(tam) / "a.db", thu_muc_sql=cu)
            db.them("thanh_vien", {"ma": "a", "ten": "A", "ai": "claude", "vai": "Kế toán", "anh": "vai:thu-quy", "luc_tao": 1})
            db.dong()
            db = CSDL(Path(tam) / "a.db")
            self.addCleanup(db.dong)
            t = db.mot("SELECT ten, anh, nv3d FROM thanh_vien")
            self.assertEqual(t, {"ten": "A", "anh": "vai:thu-quy", "nv3d": None})


class BanDongGoiTest(NenTang):
    def test_dong_goi_dung_voi_nguon(self):
        """Sửa nguon-3d mà quên chạy dong-goi.ps1 thì hỏng ở đây."""
        ghi = dict(reversed(d.split("  ", 1)) for d in (GOI / "NGUON.txt").read_text("utf-8").splitlines())
        that = {f.name: hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in NGUON.iterdir() if f.is_file()}
        self.assertEqual(ghi, that)

    def test_co_giay_phep(self):
        self.assertIn("Vitor Menoli", (GOI / "LICENSE-agent-office-3d.txt").read_text("utf-8"))
        thu_vien = (GOI / "GIAY-PHEP-THU-VIEN.md").read_text("utf-8")
        for ten in ("three", "react", "@react-three/fiber", "@react-three/drei"):
            self.assertRegex(thu_vien, rf"(?m)^#+ {re.escape(ten)}\b")

    def test_app_phuc_vu_du_tep_va_khong_goi_ra_ngoai(self):
        may = tao_may_chu(self.loi, "ma", 0)
        threading.Thread(target=may.serve_forever, daemon=True).start()
        self.addCleanup(may.server_close)
        self.addCleanup(may.shutdown)

        def lay(duong):
            c = http.client.HTTPConnection("127.0.0.1", may.server_address[1], timeout=10)
            c.request("GET", duong)
            r = c.getresponse()
            than = r.read()
            c.close()
            self.assertEqual(r.status, 200, duong)
            return r.getheader("Content-Type"), than.decode("utf-8", "replace")

        goc = "/tinh/van-phong-3d/"
        kieu, trang = lay(goc + "index.html")
        self.assertIn("text/html", kieu)
        dia_chi = re.findall(r'(?:src|href)="([^"]+)"', trang)
        self.assertTrue(any(d.endswith(".js") for d in dia_chi))
        for d in dia_chi:
            self.assertNotRegex(d, r"^(https?:)?//", "trang không được tải gì từ mạng")
            if not d.startswith("data:"):
                kieu, _ = lay(d if d.startswith("/") else goc + d.removeprefix("./"))
                self.assertIn("javascript" if d.endswith(".js") else "css", kieu)
        for css in (GOI / "assets").glob("*.css"):
            for d in re.findall(r"url\(\"?([^\")]+)", css.read_text("utf-8")):
                if not d.startswith("data:"):
                    lay(d)


def chay_js(bai, tep, bieu_thuc):
    """Chạy một biểu thức với các hàm của một tệp JS, trả về kết quả."""
    if not shutil.which("node"):
        bai.skipTest("máy không có Node")
    ma = f"const m = await import({json.dumps(tep.as_uri())}); console.log(JSON.stringify({bieu_thuc}))"
    kq = subprocess.run(["node", "--input-type=module", "-e", ma], capture_output=True, encoding="utf-8", timeout=30)
    bai.assertEqual(kq.returncode, 0, kq.stderr)
    return json.loads(kq.stdout)


class AnhSangTheoGioTest(unittest.TestCase):
    JS = NGUON / "gio-sang.js"

    def test_gio_trong_canh(self):
        kq = chay_js(self, self.JS, """[
            m.gio_canh("gio_that", new Date(2026, 11, 23, 14, 30), false),
            ...[0, 15, 30, 45].map((p) => m.gio_canh("vong_gio", new Date(2026, 11, 23, 9, p), false)),
            m.gio_canh("app", new Date(2026, 11, 23, 3), false), m.gio_canh("app", new Date(2026, 11, 23, 12), true)]""")
        self.assertEqual(kq[0], 14.5, "theo đồng hồ máy")
        self.assertEqual(kq[1:5], [6, 12, 18, 0], "60 phút đi hết sáng, trưa, chiều, tối")
        self.assertEqual(kq[5:], [16, 0], "theo app: chủ đề sáng là ban ngày, chủ đề tối là ban đêm, không nhìn đồng hồ")

    def test_anh_sang_doi_dan_ca_ngay(self):
        ngay = chay_js(self, self.JS, "Array.from({ length: 24 * 60 + 1 }, (_, p) => m.anh_sang(p / 60))")
        dem, sang, trua, chieu = (ngay[g * 60] for g in (0, 7, 12, 18))
        san = [n["nang"] * math.sin(math.radians(n["cao"])) for n in (dem, sang, trua)]
        self.assertTrue(san[0] < san[1] < san[2], "nắng rọi xuống sàn: đêm ít nhất, trưa nhiều nhất")
        self.assertEqual((trua["den"], dem["den"]), (0, 1), "trưa tắt đèn, đêm bật hết")
        self.assertTrue(0 < chieu["den"] < 1, "hoàng hôn đèn sáng dần")
        self.assertTrue(chieu["cao"] < 20 < trua["cao"], "chiều nắng xiên, trưa nắng đứng")
        self.assertEqual(ngay[0], ngay[-1], "24 giờ nối liền 0 giờ")
        so = [k for k, v in dem.items() if not isinstance(v, str)]
        for k in so:
            bien = max(n[k] for n in ngay) - min(n[k] for n in ngay)
            nhay = max(abs(a[k] - b[k]) for a, b in zip(ngay, ngay[1:]))
            self.assertLess(nhay, bien / 40, f"{k}: mỗi phút chỉ nhích một chút, không giật")
        for k in ("mau_nang", "mau_troi"):
            self.assertTrue(all(re.fullmatch(r"#[0-9a-f]{6}", n[k]) for n in ngay), k)


class NhanTenTest(unittest.TestCase):
    def test_nhan_khong_de_nhau_khong_che_mat(self):
        """Hai hàng bàn, hàng trước ngồi sát dưới hàng sau, tên dài ngắn khác nhau."""
        ds = [{"i": i, "sx": 300 + 90 * (i % 5) + 20 * (i // 5), "sy": 200 + 55 * (i // 5), "goc": 0, "hy": 228 + 55 * (i // 5), "r": 19,
               "w": (80, 165, 110)[i % 3], "h": 30, "tx": 0, "ty": 0} for i in range(10)]
        lan_1, lan_2 = chay_js(self, NGUON / "cho-nhan.js", f"((d) => [1, 2].map(() => {{ m.tim_cho(d, 1); return structuredClone(d); }}))({json.dumps(ds)})")
        self.assertEqual(lan_1, lan_2, "không ai nhúc nhích thì nhãn đứng yên")

        def o(n):
            x, day = n["sx"] + n["tx"], n["sy"] + n["goc"] + n["ty"]
            return x - n["w"] / 2, day - n["h"], x + n["w"] / 2, day

        def chung(a, b):
            return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
        for a in lan_1:
            self.assertLess(abs(a["ty"]), 90, "nhãn không trôi xa chủ")
            for b in lan_1:
                if a["i"] != b["i"]:
                    self.assertEqual(chung(o(a), o(b)), 0, "hai nhãn không đè nhau")
                    mat = b["r"] * 0.8
                    self.assertLess(chung(o(a), (b["sx"] - mat, b["hy"] - mat, b["sx"] + mat, b["hy"] + mat)) / (4 * mat * mat), 0.35, "không che mặt người khác")


class DongTacTest(unittest.TestCase):
    """Các bài trong nguon-3d/bai-nhay.json (làm bằng hình nộm Blender ở bai-nhay/), diễn qua nguon-3d/dong-tac.js."""
    JS = NGUON / "dong-tac.js"
    KHOP = ast.literal_eval(re.search(r"^KHOP = (\{.*?^\})", (GOC / "bai-nhay" / "khop.py").read_text("utf-8"), re.S | re.M)[1])

    def vi_tri(self, dang):
        """Vị trí khớp, bàn tay, bàn chân và tâm đầu từ một dáng."""
        def nhan(a, b):
            (x, y, z, w), (p, q, r, s) = a, b
            return (w * p + x * s + y * r - z * q, w * q - x * r + y * s + z * p, w * r + x * q - y * p + z * s, w * s - x * p - y * q - z * r)

        def xoay(q, v):
            return nhan(nhan(q, (*v, 0)), (-q[0], -q[1], -q[2], q[3]))[:3]

        cong = lambda a, b: tuple(x + y for x, y in zip(a, b))
        vt, huong = {}, {}
        for i, (ten, (cha, goc)) in enumerate(self.KHOP.items()):
            q = dang[3 + i * 4:7 + i * 4]
            huong[ten] = nhan(huong[cha], q) if cha else q
            vt[ten] = cong(vt[cha], xoay(huong[cha], [a - b for a, b in zip(goc, self.KHOP[cha][1])])) if cha else cong(goc, dang[:3])
        for ten, khop, xa in [("tam_dau", "dau", 0.27), *((f"tay{b}", f"tay_duoi.{b}", -0.16) for b in "LR"), *((f"chan{b}", f"cang.{b}", -0.22) for b in "LR")]:
            vt[ten] = cong(vt[khop], xoay(huong[khop], (0, xa, 0)))
        return vt

    def test_bai_nao_cung_lien_mach_dung_tren_san_tay_khong_vao_dau(self):
        bo = json.loads((NGUON / "bai-nhay.json").read_text("utf-8"))
        self.assertEqual(bo["khop"], list(self.KHOP))
        self.assertLessEqual({"the_duc", "macarena", "con_ga", "chuot", "robot", "gau", "kien"}, set(bo["bai"]))
        for ten, bai in bo["bai"].items():
            mau = chay_js(self, self.JS, f"Array.from({{ length: {math.ceil(bai['dai'] * 30) + 30} }}, (_, i) => m.dang_luc({json.dumps(ten)}, i / 30))")
            truoc = None
            self.assertGreater(sum(1 - 2 * (d[3] ** 2 + d[4] ** 2) for d in mau) / len(mau), 0.6, f"{ten}: quay lưng về phía người xem")
            for i, dang in enumerate(mau):
                vt, luc = self.vi_tri(dang), f"{ten} giây {i / 30:.2f}"
                self.assertGreater(min(vt["chanL"][1], vt["chanR"][1]), -0.02, f"{luc}: chân lún xuống sàn")
                for tay in ("tayL", "tayR"):
                    self.assertGreater(math.dist(vt[tay], vt["tam_dau"]), 0.33, f"{luc}: tay xuyên vào đầu")
                for k in vt if truoc else ():
                    self.assertLess(math.dist(vt[k], truoc[k]), 0.25, f"{luc}: {k} bị giật")
                truoc = vt

    def test_nhay_lan_luot_het_cac_bai(self):
        bai = json.loads((NGUON / "bai-nhay.json").read_text("utf-8"))["bai"]
        gap = chay_js(self, self.JS, f"Array.from({{ length: {len(bai)} * 600 }}, (_, i) => m.bai_nhay_luc(i))")
        self.assertEqual({g[0] for g in gap}, set(bai))
        for ten, luc, con in gap:
            vong = (luc + con) / bai[ten]["dai"]
            self.assertAlmostEqual(vong, round(vong), 6, f"{ten}: lượt nào cũng hết trọn bài")

    def test_khuyu_goi_cua_nhan_vat_khop_hinh_nom(self):
        """Lệch số thì tay chân trong app gập sai chỗ so với bài làm trên hình nộm."""
        khuyu, goi = map(float, re.search(r"const KHUYU = (\S+), GOI = (\S+);", (NGUON / "nhan-vat.tsx").read_text("utf-8")).groups())
        cao = lambda k: self.KHOP[k][1][1]
        self.assertAlmostEqual(khuyu, cao("tay_duoi.L") - cao("tay_tren.L"))
        self.assertAlmostEqual(goi, cao("cang.L") - cao("dui.L"))


class NoiDoiThatTest(unittest.TestCase):
    """Đội thật của app đổi thành danh sách gửi vào khung 3D (giao_dien/js/van-phong-3d.js)."""
    JS = GOC / "giao_dien" / "js" / "van-phong-3d.js"

    def test_mau_ai_giong_mau_cua_app(self):
        css = (GOC / "giao_dien" / "css" / "app.css").read_text("utf-8")
        mau = dict(re.findall(r"\.(\w+) \{ --mau-ai: (#\w+); \}", css))
        self.assertEqual(len(mau), 4)
        khai = re.search(r"const MAU_AI = \{(.*?)\}", self.JS.read_text("utf-8"))[1]
        self.assertEqual(dict(re.findall(r'(\w+): "(#\w+)"', khai)), mau)

    def doi(self, doi, the=(), luot=()):
        nguoi = [{"id": f"n{i}", "ten": f"N{i}", "vai": "Lập trình", "ai": "claude", "trang_thai": "ranh", "dang_chay": False, "bat_dau": 0, **t}
                 for i, t in enumerate(doi)]
        tt = {"doi": nguoi, "the": list(the), "luot_ngay": list(luot), "hoat_dong": {"n0": [{"luc": 5, "chu": "Sửa a.js", "loai": "dang_chay"}]}}
        return chay_js(self, self.JS, f"m.doi_3d({json.dumps(tt)}, 1000)")

    def test_trang_thai_that_doi_thanh_tu_the(self):
        ca = [
            ({"trang_thai": "dang_lam", "dang_chay": True}, "lam"),
            ({"trang_thai": "xin_quyen", "dang_chay": True}, "cho"),     # đang chạy nhưng kẹt ở chỗ xin quyền
            ({"trang_thai": "cho_duyet"}, "cho"),
            ({"trang_thai": "ranh"}, "cho"),                             # n3: có thẻ hỏi đang chờ
            ({"trang_thai": "dang_lam", "dang_chay": True}, "lam"),      # n4: có thẻ nhưng vẫn đang chạy
            ({"trang_thai": "loi"}, "loi"),
            ({"trang_thai": "mat_ket_noi"}, "mat"),
            ({"trang_thai": "chua_ket_noi"}, "mat"),
            ({"trang_thai": "dang_lam"}, "nghi"),                        # làm dở mà không có lượt nào chạy
            ({"trang_thai": "ranh"}, "xong"),                            # n9: lượt vừa xong 3 giây trước
            ({"trang_thai": "ranh"}, "nghi"),                            # n10: xong đã lâu
            ({"trang_thai": "ranh"}, "nghi"),                            # n11: vừa bị bấm dừng, không ăn mừng
        ]
        luot = [{"nguoi": n, "ket_thuc": luc, "trang_thai": s} for n, luc, s in (
            ("n9", 100, "loi"), ("n9", 997, "xong"), ("n10", 900, "xong"), ("n11", 999, "dung"))]
        kq = self.doi([t for t, _ in ca], [{"id": 1, "nguoi": "n3"}, {"id": 2, "nguoi": "n4"}, {"id": 3}], luot)
        self.assertEqual([n["tt"] for n in kq], [m for _, m in ca])

    def test_chi_dua_vao_khung_thu_can_ve(self):
        a, b, c, d, e = self.doi([
            {"dang_chay": True, "trang_thai": "dang_lam", "nhiem_vu": "bí mật", "ai": "codex"},
            {"anh": "vai:thu-quy"}, {"anh": "anh:abc.png", "vai": "Kế toán"}, {"la_truong_nhom": True, "vai": "Trưởng nhóm"},
            {"anh": "vai:thu-quy", "nv3d": "ky-su-ai"}])
        self.assertEqual(a, {"ma": "n0", "ten": "N0", "vai": "Lập trình", "mau": "#4CC38A", "tt": "lam", "lam": "Đang sửa a.js", "nv": "lap-trinh-vien-full-stack"})
        self.assertEqual(b["nv"], "thu-quy", "đã chọn ảnh trong bộ thì nhân vật theo ảnh đó")
        self.assertEqual(c["nv"], "ke-toan-tong-hop", "ảnh tự tải lên thì theo chức danh")
        self.assertEqual(d["nv"], "quan-ly-du-an-it-pm")
        self.assertEqual(e["nv"], "ky-su-ai", "đã chọn nhân vật thì không theo ảnh nữa")


if __name__ == "__main__":
    unittest.main()
