"""Chrome riêng của app: hỏi trước khi bấm nút tốn credit, tệp tải về nằm trong dự án và không ghi đè, chỉ người được bật mới dùng được."""

import http.server
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

GOC = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(GOC), str(GOC / "vanphong")]

import mcp_chrome  # noqa: E402
from test_luong import NenLuong, git  # noqa: E402
from vanphong import cai_dat, chrome_rieng, loi_dan  # noqa: E402
from vanphong.du_an import LoiDuAn  # noqa: E402
from vanphong.nhieu_du_an import ToaNha  # noqa: E402
from vanphong.tim_lenh import ThieuPhanMem  # noqa: E402

CHUP = '''## Latest page snapshot
uid=1_0 RootWebArea "Flow" url="https://flow.google.com/project/1"
  uid=1_1 textbox "What do you want to create?" multiline value="con mèo"
  uid=1_2 button "arrow_forwardCreate" focusable
  uid=1_3 button
  uid=1_4 button "Settings"
  uid=1_5 "Create"
  uid=1_6 link "Trợ giúp" url="https://flow.google.com/tro-giup"
'''
# bộ công cụ giả: có hai công cụ, chụp trang thì trả CHUP (hoặc tệp .trang nếu bài kiểm có ghi), còn lại nhắc lại lời gọi
MCP_GIA = f'''import json, os, sys
def trang(p):
    f = __file__ + ".trang"
    return open(f, encoding="utf-8").read() if os.path.exists(f) else {CHUP!r} + json.dumps(p["arguments"])
for d in sys.stdin:
    t = json.loads(d); m = t.get("method"); p = t.get("params") or {{}}
    if t.get("id") is None or m.startswith("notifications/"): continue
    if m == "initialize": kq = {{"khai": p["capabilities"]}}
    elif m == "tools/list": kq = {{"tools": [{{"name": "click"}}, {{"name": "evaluate_script"}}, {{"name": "take_snapshot", "inputSchema": {{"properties": {{"verbose": {{"type": "boolean"}}}}}}}}]}}
    elif p["name"] == "list_pages": kq = {{"content": [{{"type": "text", "text": "## Pages\\n1: about:blank [selected]\\n7: about:blank#" + open(__file__ + ".tab").read()}}]}}
    elif p["name"] == "take_snapshot": kq = {{"content": [{{"type": "text", "text": trang(p)}}]}}
    else: kq = {{"content": [{{"type": "text", "text": "đã chạy " + p["name"] + ("\\n## Opened pages\\n8: T" if p["arguments"].get("uid") == "1_6" else "")}}]}}
    if m == "tools/call": print(p["name"], json.dumps(p["arguments"]), file=open(__file__ + ".ghi", "a"))
    print(json.dumps({{"jsonrpc": "2.0", "id": t["id"], "result": kq}}), flush=True)
'''


class KhiNaoHoi(unittest.TestCase):
    def test_nut_ton_credit_thi_hoi_nut_thuong_thi_khong(self):
        hoi = lambda ten, nhan="", **ts: chrome_rieng.can_hoi(ten, ts, nhan)
        for nhan in ("arrow_forwardCreate", "Tạo video", "arrow_forward", "Generate", "Xóa", "Buy credits", ""):
            self.assertTrue(hoi("click", nhan)["khoa"], nhan)
            self.assertNotIn("khoa_luon", hoi("click", nhan), "không có nút Luôn cho phép")
        self.assertIn("“Create”", hoi("click", "arrow_forwardCreate")["ngan"])
        self.assertIn("“arrow_forward”", hoi("click", "arrow_forward")["ngan"])
        for nhan in ("Settings", "ô nhập", "Tải xuống", "Download", "16:9"):
            self.assertIsNone(hoi("click", nhan), nhan)
        for phim in ("Enter", "Control+Enter", "NumpadEnter", "Space", " "):
            self.assertTrue(hoi("press_key", key=phim), phim)
        for phim in ("Tab", "Shift+Tab", "ArrowDown", "Control+A"):
            self.assertIsNone(hoi("press_key", key=phim), phim)
        self.assertTrue(hoi("type_text", text="mèo", submitKey="Enter"))
        self.assertTrue(hoi("type_text", text="mèo\n"))
        self.assertIsNone(hoi("type_text", text="mèo"))
        self.assertTrue(hoi("handle_dialog", action="accept"))
        self.assertTrue(hoi("upload_file", filePaths=["a.png"]))
        self.assertIsNone(hoi("take_snapshot"))

    def test_trang_moi_thi_hoi_theo_tung_trang(self):
        x = chrome_rieng.can_hoi("new_page", {"url": "https://flow.google.com/a"}, "")
        self.assertEqual(x["khoa_luon"], "chrome:flow.google.com")
        self.assertIsNone(chrome_rieng.can_hoi("navigate_page", {"type": "reload"}, ""))
        for url in ("file:///C:/Users", "chrome://settings", "javascript:alert(1)", ""):
            with self.assertRaises(LoiDuAn, msg=url):
                chrome_rieng.can_hoi("new_page", {"url": url}, "")

    def test_doc_chu_tren_nut(self):
        mcp_chrome.hoc(CHUP)
        self.assertEqual([mcp_chrome.nut[f"1_{i}"] for i in range(1, 6)], ["ô nhập", "arrow_forwardCreate", "", "Settings", "Create"])
        self.assertEqual(mcp_chrome.trang, {"ten": "Flow", "url": "https://flow.google.com/project/1"})

    def test_rut_gon_ban_doc_trang(self):
        dai = "mô tả " * 40
        self.assertEqual(mcp_chrome.rut_gon(f'''## Latest page snapshot
uid=1_0 RootWebArea "Báo" url="https://bao.vn/a"
  uid=1_1 link "Trang chủ" description="{dai}" url="https://bao.vn/" focusable
  uid=1_2 link url="https://bao.vn/khong-ten"
    uid=1_3 radio "Nhỏ" checked
    uid=1_4 "Nhỏ"
    uid=1_5 "Nhỏ"
  uid=1_6 LineBreak "
"
  uid=1_7 " "
  uid=1_8 link "Hai
dòng" url="https://bao.vn/2"
  uid=1_9 "{dai}"
  uid=1_10 textbox "Địa chỉ" value="xem url=https://bao.vn/3"
## Pages
2: https://bao.vn/a [selected]'''), f'''## Latest page snapshot
uid=1_0 RootWebArea "Báo" url="https://bao.vn/a"
  uid=1_1 link "Trang chủ" description="{dai[:100]}…" focusable
  uid=1_2 link url="https://bao.vn/khong-ten"
    uid=1_3 radio "Nhỏ" checked
    uid=1_5 "Nhỏ"
  uid=1_8 link "Hai
dòng"
  uid=1_9 "{dai}"
  uid=1_10 textbox "Địa chỉ" value="xem url=https://bao.vn/3"
## Pages
2: https://bao.vn/a [selected]''')
        for chu in ("đã chạy click", "", "1: about:blank [selected]\n"):
            self.assertEqual(mcp_chrome.rut_gon(chu), chu)

    def test_trang_dai_chi_dua_nut_va_tim_duoc_phan_con_lai(self):
        dau, giua = '## Latest page snapshot\nuid=1_0 RootWebArea "Báo" url="https://bao.vn/"\n', "".join(f'  uid=2_{i} link "Tin {i}"\n  uid=3_{i} "đoạn {i}"\n' for i in range(900))
        dai = dau + '  uid=1_1 textbox "Tìm"\n' + giua + '  uid=1_2 button "Tạo"\n  uid=1_3 progressbar "45%"\n'
        ngan = mcp_chrome.thu_khung(dai)
        self.assertTrue(ngan.startswith(dau + '  uid=1_1 textbox "Tìm"\n  uid=1_2 button "Tạo"\n  uid=1_3 progressbar "45%"\n'), ngan[:300])
        self.assertIn("1800", ngan, "nói rõ đã ẩn bao nhiêu phần tử")
        self.assertEqual(mcp_chrome.thu_khung(dau + giua[:5000]), dau + giua[:5000], "trang ngắn thì giữ nguyên")
        thay = mcp_chrome.tim_trong(dai, "ĐOẠN 70$|đoạn 500\"")
        self.assertIn('uid=3_500 "đoạn 500"', thay)
        self.assertIn('uid=2_500 link "Tin 500"', thay, "kèm dòng quanh đó")
        self.assertNotIn("đoạn 503", thay)
        self.assertIn("Không thấy", mcp_chrome.tim_trong(dai, "không có đâu"))
        self.assertIn("đoạn 1(", mcp_chrome.tim_trong('uid=1_1 "đoạn 1("', "1("), "mẫu sai thì tìm đúng chữ đó")
        nhieu = mcp_chrome.tim_trong(dai, "Tin")
        self.assertLess(len(nhieu), mcp_chrome.DAI + 300)
        self.assertIn("900 dòng khớp", nhieu)


class TimTrinhDuyet(unittest.TestCase):
    def test_khong_co_edge_chrome_thi_lay_trinh_duyet_nhan_chromium(self):
        with tempfile.TemporaryDirectory() as t:
            ie, coc = Path(t) / "IE/iexplore.exe", Path(t) / "CocCoc/browser.exe"
            for f in (ie, coc, coc.parent / "156.0/v8_context_snapshot.bin"):
                f.parent.mkdir(parents=True, exist_ok=True)
                f.touch()
            trong = dict.fromkeys(("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"), str(Path(t) / "trong"))
            with mock.patch.dict(os.environ, trong), mock.patch.object(chrome_rieng, "_trinh_duyet_da_cai", lambda: [Path(t) / "da-go.exe", ie, coc]):
                self.assertEqual(chrome_rieng.tim_trinh_duyet(), str(coc))
            with mock.patch.dict(os.environ, trong), mock.patch.object(chrome_rieng, "_trinh_duyet_da_cai", lambda: [ie]):
                self.assertRaisesRegex(LoiDuAn, "Chromium", chrome_rieng.tim_trinh_duyet)


class ThieuPhanMemThiHoi(unittest.TestCase):
    def test_bat_cong_tac_ma_thieu_node_hay_trinh_duyet(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(cai_dat, "THU_MUC_DU_LIEU", Path(t)), mock.patch.object(chrome_rieng.subprocess, "run") as chay:
            with mock.patch.object(chrome_rieng, "co_chuong_trinh", lambda x: False):
                with mock.patch.object(chrome_rieng, "tim_trinh_duyet", lambda: "edge"), self.assertRaises(ThieuPhanMem) as e:
                    chrome_rieng.ChromeRieng().cai()
                self.assertEqual(e.exception.thieu["ma"], "node")
                with mock.patch.object(chrome_rieng, "tim_trinh_duyet", mock.Mock(side_effect=ThieuPhanMem("trinh_duyet"))), self.assertRaises(ThieuPhanMem) as e:
                    chrome_rieng.ChromeRieng().cai()
                self.assertEqual(e.exception.thieu["ma"], "trinh_duyet")
        chay.assert_not_called()


class QuaApp(NenLuong):
    def setUp(self):
        super().setUp()
        gia = self.goc / "mcp_gia.py"
        gia.write_text(MCP_GIA, "utf-8")
        for ten, thay in (("tep_cong_cu", lambda s: gia), ("cai", lambda s: None), ("san_sang", lambda s, phong, tm: tm.mkdir(exist_ok=True))):
            vo = mock.patch.object(chrome_rieng.ChromeRieng, ten, thay)
            vo.start()
            self.addCleanup(vo.stop)
        vo = mock.patch.object(chrome_rieng.shutil, "which", lambda x, **k: sys.executable)
        vo.start()
        self.addCleanup(vo.stop)
        self.lenh("them_thanh_vien", ten="Làm ảnh", vai="Thiết kế", ai="claude")
        self.ma = next(t["ma"] for t in self.vp.ds_tv() if t["ten"] == "Làm ảnh")

    def noi(self):
        kn = self.vp._lay_kn(self.vp.tv(self.ma), 0)
        m = kn.mcp_chrome
        p = subprocess.Popen([m["command"], *m["args"]], env={**os.environ, **m["env"]}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.addCleanup(lambda: (p.kill(), p.wait(), p.stdin.close(), p.stdout.close()))
        ra = queue.Queue()
        threading.Thread(target=lambda: [ra.put(json.loads(d)) for d in p.stdout], daemon=True).start()
        self.ma_goi = 0

        def goi(pt, **ts):
            self.ma_goi += 1
            p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.ma_goi, "method": pt, "params": ts}) + "\n")
            p.stdin.flush()
            return ra
        return goi

    def test_chua_mo_du_an_van_dang_nhap_duoc(self):
        """Nút nằm ở trang Tài khoản, trang này mở được khi chưa có dự án."""
        with mock.patch.object(chrome_rieng.ChromeRieng, "dang_nhap") as mo:
            r = ToaNha(cai_dat.CaiDat(self.goc / "cd-trong.json")).xu_ly("chrome_dang_nhap", {})
        self.assertTrue(r.get("ok"), r)
        mo.assert_called_once()

    def test_cua_so_dang_nhap_con_mo_tu_lan_chay_truoc_thi_bao_ngay(self):
        with mock.patch.object(cai_dat, "THU_MUC_DU_LIEU", self.goc / "dl"), mock.patch.object(chrome_rieng.subprocess, "Popen") as mo:
            c = chrome_rieng.ChromeRieng()
            c.ho_so.mkdir(parents=True)
            (c.ho_so / "lockfile").touch()  # trình duyệt giữ tệp này tới khi tắt hẳn
            with self.assertRaisesRegex(LoiDuAn, "để đăng nhập"):
                c._mo()
        mo.assert_not_called()

    def test_bat_cong_tac_moi_dung_duoc_va_bam_tao_thi_hien_the(self):
        xin = lambda kn: [self.vp._quyet_quyen(kn, yc)[0] for yc in (
            {"loai": "acp", "tc": {"name": "call_mcp_tool", "rawInput": {"ServerName": "chrome_rieng", "ToolName": "click"}}},
            {"loai": "claude", "ten": "dung_chrome", "dau_vao": {"cong_cu": "take_snapshot"}})]
        self.assertEqual(xin(self.vp._lay_kn(self.vp.tv(self.ma), 0)), ["tu_choi"] * 2, "chưa bật công tắc")
        self.lenh("sua_thanh_vien", ma=self.ma, dung_chrome=True)
        self.assertEqual(xin(self.vp._lay_kn(self.vp.tv(self.ma), 0)), ["cho_phep"] * 2)
        self.assertTrue(next(t for t in self.vp.xem_doi() if t["ma"] == self.ma)["dung_chrome"])
        self.tu_tra_loi_quyen = "tay"
        self.vp.dat_tu_duyet(1)  # Tự duyệt cũng không được bấm thay
        goi = self.noi()
        self.assertEqual(goi("initialize", capabilities={"roots": {}}).get(timeout=20)["result"]["khai"], {})
        ds = goi("tools/list").get(timeout=20)["result"]["tools"]
        self.assertEqual([t["name"] for t in ds], ["click", "take_snapshot", "wait_for", "lam_loat"])
        self.assertEqual(list(ds[1]["inputSchema"]["properties"]), ["tim"], "bản đủ rất dài, có là AI chọn ngay")
        chu = lambda r: (r["result"]["content"][0]["text"], bool(r["result"].get("isError")))
        gon, du = (chu(goi("tools/call", name="take_snapshot", arguments={"pageId": 2, **them}).get(timeout=20))[0] for them in ({}, {"verbose": True}))
        tim = chu(goi("tools/call", name="take_snapshot", arguments={"pageId": 2, "tim": "trợ GIÚP"}).get(timeout=20))[0]
        self.assertIn('uid=1_6 link "Trợ giúp"', tim)
        self.assertNotIn("Settings", tim[tim.index("Create"):])
        self.assertIn('url="https://flow.google.com/tro-giup"', chu(goi("tools/call", name="take_snapshot", arguments={"pageId": 2, "tim": "url=.*tro-giup"}).get(timeout=20))[0])
        self.assertIn('link "Trợ giúp"\n', gon)
        self.assertEqual(du, gon, "AI vẫn xin bản đủ thì cũng không chuyển cho bộ công cụ")
        self.assertIn('{"pageId": 2}', gon, "bộ công cụ không nhận lựa chọn riêng của app")
        self.assertEqual(chu(goi("tools/call", name="evaluate_script", arguments={}).get(timeout=20)), ("Không có công cụ này.", True))
        self.assertEqual(chu(goi("tools/call", name="click", arguments={"uid": "1_4"}).get(timeout=20)), ("đã chạy click", False))
        goi("tools/call", name="fill", arguments={"uid": "1_1", "value": "một con mèo"}).get(timeout=20)
        for chon, ket in (("tu_choi", True), ("cho_phep", False)):
            ra = goi("tools/call", name="click", arguments={"uid": "1_2"})
            the = self.cho(lambda: self.the("quyen"), mo_ta="thẻ hỏi trước khi bấm tạo")
            self.assertIn("một con mèo", the["chi_tiet"])
            self.assertIn("https://flow.google.com/project/1", the["chi_tiet"])
            self.assertTrue(the["khoa"])
            self.assertTrue(ra.empty(), "chưa bấm khi người dùng chưa trả lời")
            self.lenh("tra_loi_the", id=the["id"], chon=chon)
            self.assertEqual(chu(ra.get(timeout=20))[1], ket)
        self.assertIn(f"/{chrome_rieng.TAI_VE}/", (self.da / ".git/info/exclude").read_text("utf-8").splitlines())

    def test_luon_cho_phep_mot_trang(self):
        self.lenh("sua_thanh_vien", ma=self.ma, dung_chrome=True)
        kn = self.vp._lay_kn(self.vp.tv(self.ma), 0)
        self.tu_tra_loi_quyen = "tay"
        mo = lambda url: self.vp._quyet_quyen(kn, {"loai": "claude", "ten": "dung_chrome", "dau_vao": {"cong_cu": "new_page", "tham_so": {"url": url}}})[0]
        kq = queue.Queue()
        threading.Thread(target=lambda: kq.put(mo("https://flow.google.com/")), daemon=True).start()
        the = self.cho(lambda: self.the("quyen"), mo_ta="thẻ mở trang")
        self.lenh("tra_loi_the", id=the["id"], chon="luon")
        self.assertEqual(kq.get(timeout=20), "luon")
        self.assertEqual(mo("https://flow.google.com/khac"), "cho_phep")
        self.assertEqual(mo("file:///C:/"), "tu_choi")

    def test_loi_dan_va_truong_nhom(self):
        self.lenh("sua_thanh_vien", ma=self.ma, dung_chrome=True)
        self.lenh("sua_thanh_vien", ma="truong_nhom", dung_chrome=True)
        self.assertFalse(self.vp.tv("truong_nhom")["dung_chrome"], "trưởng nhóm giao việc, không tự dùng")
        doi = self.vp.ds_tv()
        chu = {t["ma"]: loi_dan._phan_chung(str(self.da), {**t, "ky_nang": []}, doi, False) for t in doi}
        self.assertIn(str(self.da / chrome_rieng.TAI_VE), chu[self.ma])
        self.assertNotIn("## Trình duyệt riêng", chu["truong_nhom"])
        self.assertIn("dùng được trình duyệt", chu["truong_nhom"], "trưởng nhóm biết giao cho ai")


    def test_mo_trang_trong_cua_so_rieng_va_chup_tab_bi_che(self):
        self.lenh("sua_thanh_vien", ma=self.ma, dung_chrome=True)
        tab, ghi = self.goc / "mcp_gia.py.tab", self.goc / "mcp_gia.py.ghi"
        goi = self.noi()
        lam = lambda ten, **ts: [c["text"] for c in goi("tools/call", name=ten, arguments=ts).get(timeout=20)["result"]["content"]]
        with mock.patch.object(chrome_rieng.ChromeRieng, "mo_tab", lambda s, dau: tab.write_text(dau)), mock.patch.object(chrome_rieng.MAY, "luc_tab", 0.0):
            self.assertEqual(lam("new_page", url="https://flow.google.com/a", background=False), ["Tab của bạn: pageId=7\nđã chạy navigate_page\n" + mcp_chrome.rut_gon(CHUP) + '{"pageId": 7}'], "đưa luôn nội dung trang, đỡ một bước")
            lam("select_page", pageId=7, bringToFront=True)
            lam("take_screenshot", pageId=7)
            self.assertEqual(chrome_rieng.MAY.luc_tab, 0.0)
            lam("take_snapshot", pageId=7)
            lam("click", pageId=7, uid="1_6")
            lam("take_screenshot", pageId=7)
            self.assertGreater(chrome_rieng.MAY.luc_tab, 0, "app biết để trả bàn phím lại cho người dùng")
        self.assertEqual([d for d in ghi.read_text().splitlines() if not d.startswith("list_pages")], [
            'navigate_page {"pageId": 7, "type": "url", "url": "https://flow.google.com/a"}', 'take_snapshot {"pageId": 7}', 'select_page {"pageId": 7}', 'take_screenshot {"pageId": 7}',
            'take_snapshot {"pageId": 7}', 'click {"pageId": 7, "uid": "1_6"}', 'select_page {"pageId": 7, "bringToFront": true}', 'take_screenshot {"pageId": 7}'])


    def _trang(self, them: str = "", *bo: str):
        """Đổi nội dung trang mà bộ công cụ giả chụp được."""
        tam = self.goc / "trang.tam"
        tam.write_text("".join(d + "\n" for d in CHUP.splitlines() if not any(b in d for b in bo)) + them, "utf-8")
        os.replace(tam, self.goc / "mcp_gia.py.trang")

    def _goi_san(self):
        self.lenh("sua_thanh_vien", ma=self.ma, dung_chrome=True)
        goi = self.noi()

        def lam(ten, **ts):
            kq = goi("tools/call", name=ten, arguments=ts).get(timeout=20)["result"]
            return kq["content"][0]["text"], bool(kq.get("isError"))
        return goi, lam

    def test_cho_chu_hien_ra_hoac_bien_mat(self):
        """Chờ đúng cái AI nhìn thấy trong bản chụp trang; hết giờ thì đưa luôn nội dung trang chứ không chỉ báo lỗi."""
        _, lam = self._goi_san()
        self._trang('  uid=2_0 "Đang trong hàng đợi"\n')
        threading.Timer(0.8, self._trang, ['  uid=3_0 image "Ảnh mèo"\n']).start()
        luc = time.monotonic()
        chu, loi = lam("wait_for", pageId=2, mat=["hàng đợi", "%"], timeout=15000)
        self.assertLess(time.monotonic() - luc, 6)
        self.assertEqual((loi, "Ảnh mèo" in chu), (False, True), chu)
        threading.Timer(0.8, self._trang, ['  uid=4_0 button "Tải xuống"\n']).start()
        self.assertIn('uid=4_0 button "Tải xuống"', lam("wait_for", pageId=2, text=["Download", "Tải xuống"], timeout=15000)[0])
        chu, loi = lam("wait_for", pageId=2, text=["không có đâu"], timeout=300)
        self.assertIn("không có đâu", chu)
        self.assertIn('uid=4_0 button "Tải xuống"', chu, "có sẵn trang, khỏi mất một bước chụp lại")
        self.assertFalse(loi)

    def test_gop_nhieu_thao_tac_van_hoi_truoc_nut_ton_credit(self):
        _, lam = self._goi_san()
        ghi = self.goc / "mcp_gia.py.ghi"
        self.tu_tra_loi_quyen = "tay"
        buoc = [{"cong_cu": "click", "nut": "settings"}, {"cong_cu": "fill", "nut": "What do you want to create?", "value": "mèo mướp"},
                {"cong_cu": "click", "nut": "arrow_forwardCreate", "vai": "button"}, {"cong_cu": "press_key", "key": "Escape"}]
        for chon in ("tu_choi", "cho_phep"):
            ghi.unlink(missing_ok=True)
            kq = queue.Queue()
            threading.Thread(target=lambda: kq.put(lam("lam_loat", pageId=2, buoc=buoc)), daemon=True).start()
            the = self.cho(lambda: self.the("quyen"), mo_ta="thẻ hỏi trước khi bấm tạo")
            self.assertIn("“Create”", the["ngan"])
            self.assertIn("mèo mướp", the["chi_tiet"])
            self.lenh("tra_loi_the", id=the["id"], chon=chon)
            chu, loi = kq.get(timeout=20)
            da = [d for d in ghi.read_text().splitlines() if not d.startswith("take_snapshot")]
            dau = ['click {"uid": "1_4", "pageId": 2}', 'fill {"value": "m\\u00e8o m\\u01b0\\u1edbp", "uid": "1_1", "pageId": 2}']
            sau = ['click {"uid": "1_2", "pageId": 2}', 'press_key {"key": "Escape", "pageId": 2}']
            self.assertEqual([(d.split()[0], json.loads(d.split(" ", 1)[1])) for d in da],
                             [(d.split()[0], json.loads(d.split(" ", 1)[1])) for d in dau + (sau if chon == "cho_phep" else [])])
            self.assertEqual(loi, chon == "tu_choi", chu)
            self.assertIn('uid=1_4 button "Settings"', chu, "xong hay dừng giữa chừng đều đưa nội dung trang")
        self.assertIn("4 bước", chu)

    def test_gop_buoc_gap_cho_la_thi_dung(self):
        goi, lam = self._goi_san()
        ghi = self.goc / "mcp_gia.py.ghi"
        self._trang('  uid=2_0 radio "Settings"\n  uid=2_1 button "Mở" disableable disabled\n')
        with self.subTest("trùng tên thì hỏi lại, không đoán"):
            chu, loi = lam("lam_loat", pageId=2, buoc=[{"cong_cu": "click", "nut": "Settings"}])
            self.assertTrue(loi)
            self.assertIn("uid=2_0 radio", chu)
        with self.subTest("ghi rõ vai thì bấm được, nút mờ thì đợi sáng lên"):
            threading.Timer(0.8, self._trang, ['  uid=2_0 radio "Settings"\n  uid=2_1 button "Mở"\n']).start()
            chu, loi = lam("lam_loat", pageId=2, buoc=[{"cong_cu": "click", "nut": "Settings", "vai": "radio"}, {"cong_cu": "click", "nut": "Mở"}])
            self.assertFalse(loi, chu)
            self.assertEqual([json.loads(d.split(" ", 1)[1])["uid"] for d in ghi.read_text().splitlines() if d.startswith("click")], ["2_0", "2_1"])
        with self.subTest("không gộp được công cụ khác"):
            for ten in ("new_page", "evaluate_script", "lam_loat"):
                self.assertTrue(lam("lam_loat", pageId=2, buoc=[{"cong_cu": ten, "url": "https://a.vn"}])[1], ten)
        with self.subTest("người dùng bấm Dừng thì bỏ các bước còn lại"):
            ghi.unlink()
            ra = goi("tools/call", name="lam_loat", arguments={"pageId": 2, "buoc": [{"cong_cu": "wait_for", "text": ["chưa có"], "timeout": 9000}, {"cong_cu": "click", "uid": "1_4"}]})
            time.sleep(0.6)
            goi("notifications/cancelled", requestId=self.ma_goi)
            self.assertTrue(ra.get(timeout=5)["result"]["isError"])
            self.assertNotIn("click", ghi.read_text())


class ChromeThat(unittest.TestCase):
    """Chrome thật, chạy ẩn, hồ sơ tạm, trang trên máy."""

    def test_tai_ve_hai_du_an_khong_ghi_de_va_dong_em(self):
        try:
            chrome_rieng.tim_trinh_duyet()
        except LoiDuAn:
            self.skipTest("máy không có trình duyệt nhân Chromium")

        class Trang(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Disposition", 'attachment; filename="anh.png"')
                self.end_headers()
                self.wfile.write(self.path.encode())
        may = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Trang)
        self.addCleanup(may.server_close)
        self.addCleanup(may.shutdown)
        threading.Thread(target=may.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, mock.patch.object(cai_dat, "THU_MUC_DU_LIEU", Path(t) / "app"), \
                mock.patch.dict(os.environ, {"VP_CHROME_AN": "1"}):
            c, tin, ban = chrome_rieng.ChromeRieng(), [], []
            phong = {x: mock.Mock(he_thong=tin.append, dang_dung_chrome=lambda x=x: x in ban) for x in "ab"}

            def tai(x, duong, so):
                c.san_sang(phong[x], Path(t) / x)
                cong = (c.ho_so / "DevToolsActivePort").read_text().split()[0]
                import urllib.request
                urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{cong}/json/new?http://127.0.0.1:{may.server_port}/{duong}", method="PUT"), timeout=10).close()
                het = time.time() + 15
                while len(tin) < so and time.time() < het:
                    time.sleep(0.05)
            tai("a", "1", 1)
            tai("a", "2", 2)
            tai("b", "3", 3)
            doc = lambda x: {f.name: f.read_text() for f in (Path(t) / x).iterdir()}
            self.assertEqual(doc("a"), {"anh.png": "/1", "anh (2).png": "/2"})
            self.assertEqual(doc("b"), {"anh.png": "/3"})
            self.assertIn("tai-ve-chrome/anh (2).png", tin[1])
            ban.append("b")
            with self.assertRaisesRegex(LoiDuAn, "dự án khác"):
                c.san_sang(phong["a"], Path(t) / "a")
            c.hien = True
            c._gui("Browser.close")  # như người dùng đang xem rồi tự đóng cửa sổ
            het = time.time() + 5
            while c._ws and time.time() < het:
                time.sleep(0.05)
            self.assertFalse(c.hien, "lần mở sau không loé lên màn hình")
            c.dong()
            self.assertFalse((c.ho_so / "lockfile").exists(), "Chrome đã tắt hẳn")
            self.assertIsNone(c._noi())

    @unittest.skipUnless(chrome_rieng.TREN_WINDOWS, "ẩn cửa sổ chỉ có trên Windows")
    def test_cua_so_khuat_xem_an_lai_van_chup_duoc(self):
        """Cửa sổ thật, nháy trên màn hình chưa tới một giây."""
        try:
            chrome_rieng.tim_trinh_duyet()
        except LoiDuAn:
            self.skipTest("máy không có trình duyệt nhân Chromium")
        import urllib.request
        import websocket
        from ctypes import byref, wintypes
        u, ban_phim = chrome_rieng._u32, chrome_rieng._u32.GetForegroundWindow
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, mock.patch.object(cai_dat, "THU_MUC_DU_LIEU", Path(t) / "app"):
            c, nut = chrome_rieng.ChromeRieng(), []
            phong = mock.Mock(phat_phan=lambda x: nut.append(c.trang_thai(phong)))
            self.addCleanup(c.dong)
            with self.assertRaisesRegex(LoiDuAn, "đang đóng"):
                c.xem(True)
            c.san_sang(phong, Path(t) / "a")
            h, = chrome_rieng.cua_so(c._pid)

            def cho():
                o = wintypes.RECT()
                u.GetWindowRect(h, byref(o))
                phu = bool(u.GetWindowLongW(h, chrome_rieng.KIEU_MO_RONG) & chrome_rieng.CUA_SO_PHU)
                self.assertEqual((bool(u.IsWindowVisible(h)), bool(u.IsIconic(h))), (True, False))
                self.assertNotEqual(ban_phim() & 0xFFFFFFFF, h & 0xFFFFFFFF, "không giành bàn phím")
                self.assertEqual(phu, o.right < 0, "khuất thì cũng không có trên thanh tác vụ")
                return o.left, o.top, o.right, o.bottom

            def chup():
                cong = (c.ho_so / "DevToolsActivePort").read_text().split()[0]
                tab = next(x for x in json.load(urllib.request.urlopen(f"http://127.0.0.1:{cong}/json")) if x["type"] == "page")
                ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=5, suppress_origin=True)
                ws.send('{"id": 1, "method": "Page.captureScreenshot"}')
                self.assertIn("data", json.loads(ws.recv())["result"])
                ws.close()
            khuat = cho()
            self.assertLess(khuat[2], 0)
            chup()
            c.xem(True)
            hien = cho()
            self.assertGreater(hien[2], 0)
            c.san_sang(phong, Path(t) / "a")
            self.assertEqual(cho(), hien, "người dùng đang xem thì AI gọi tiếp không làm mất cửa sổ")
            c.xem(False)
            self.assertEqual(cho(), khuat)
            chup()
            c.xem(True)
            u.ShowWindow(h, 6)
            c.san_sang(phong, Path(t) / "a")
            self.assertEqual((cho(), c.trang_thai(phong)), (khuat, "an"), "người dùng thu nhỏ thì coi như ẩn")
            chup()
            # AI mở thêm trang: cửa sổ riêng, khuất ngay từ đầu, không giành bàn phím
            c.mo_tab("moi")
            het = time.time() + 5
            while len(chrome_rieng.cua_so(c._pid)) < 2 and time.time() < het:
                time.sleep(0.02)
            pid = wintypes.DWORD()
            cua_chrome = lambda: (u.GetWindowThreadProcessId(ban_phim(), byref(pid)), pid.value == c._pid)[1]
            for _ in range(20):
                time.sleep(0.02)
                self.assertFalse(cua_chrome(), "không giành bàn phím")
            cu, h = h, next(x for x in chrome_rieng.cua_so(c._pid) if x != h)
            self.assertLess(cho()[2], 0)
            # link tự mở tab mới thì Chrome giành bàn phím: app trả lại
            c._gui("Target.createTarget", url="about:blank#link")
            het = time.time() + 1.5
            while not cua_chrome() and time.time() < het:
                time.sleep(0.002)
            het = time.time() + 1.5
            while cua_chrome() and time.time() < het:
                time.sleep(0.01)
            self.assertFalse(cua_chrome(), "trả bàn phím về cửa sổ người dùng đang dùng")
            h = cu
            c.dong()
            self.assertFalse(json.loads((c.ho_so / "Default/Preferences").read_text("utf-8")).get("account_info"), "Edge không tự đăng nhập tài khoản Microsoft của máy")
            het = time.time() + 5
            while nut[-1:] != [""] and time.time() < het:
                time.sleep(0.05)
            self.assertEqual(nut, ["an", "an", ""], "nút Xem Chrome hiện khi mở, đổi lại khi bị thu nhỏ, mất khi đóng")
            c.san_sang(phong, Path(t) / "a")
            c.xem(True)
            h, = chrome_rieng.cua_so(c._pid)
            self.assertEqual(cho()[:2], hien[:2], "mở lại không nằm ngoài màn hình vì Chrome nhớ chỗ khuất")


if __name__ == "__main__":
    unittest.main()
