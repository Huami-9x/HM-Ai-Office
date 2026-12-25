"""Đứng giữa AI và chrome-devtools-mcp (chạy qua stdio, chỉ dùng thư viện chuẩn): python mcp_chrome.py <lệnh chạy chrome-devtools-mcp...>

Chỉ đưa cho AI các công cụ cần dùng. Trước mỗi lần gọi thì hỏi app: app mở Chrome riêng và hỏi người dùng khi cần.
"""

import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import uuid

from mcp_vanphong import _goi_app

CHO = [x for x in os.environ.get("VP_CONG_CU", "").split(",") if x]
DONG = re.compile(r'^\s*uid=(\S+)(?:[ \t]+([A-Za-z]\w*))?(?:[ \t]+"((?:[^"\\]|\\.)*)")?(.*)$', re.M)
DAI = 20_000  # ký tự; dài hơn thì chỉ đưa khung trang
O_NHAP = {"textbox", "searchbox", "combobox", "spinbutton"}  # bấm vào ô nhập thì không cần hỏi, dù lời gợi ý trong ô có chữ "tạo"

_khoa_ra = threading.Lock()
_khoa_vao = threading.Lock()
_goi: dict = {}  # mã yêu cầu -> phương thức
_rieng: dict = {}  # mã yêu cầu do chính tệp này hỏi bộ công cụ -> hàng đợi trả lời
_tab_link = threading.Event()  # đã có link tự mở tab mới, che mất tab đang làm
_tim: dict = {}  # mã yêu cầu chụp trang -> chữ AI muốn tìm
_huy: set = set()  # mã yêu cầu AI đã bỏ, ví dụ người dùng bấm Dừng
_luong = threading.local()  # .ma: mã yêu cầu luồng này đang làm
nut: dict[str, str] = {}  # uid -> chữ trên nút
trang: dict = {}
da_dien: list[str] = []

LOAT = ("click", "fill", "press_key", "type_text", "hover", "wait_for")
_CHU = {"type": "array", "items": {"type": "string"}}
_CHO = {"text": {**_CHU, "description": "Chờ tới khi có một trong các chữ này. Phân biệt hoa thường"},
        "mat": {**_CHU, "description": "Chờ tới khi không còn chữ nào trong số này, ví dụ chữ báo đang chạy, đang xếp hàng, %"},
        "timeout": {"type": "integer", "description": "Mili giây, mặc định 30000, tối đa 120000"}}
CUA_APP = {  # công cụ app tự làm. wait_for gốc: phần tử khớp đầu tiên bị ẩn thì chờ tới hết giờ dù chữ đã hiện ở chỗ khác
    "wait_for": {"description": "Chờ trang có hoặc hết một đoạn chữ, tìm trong đúng nội dung mà take_snapshot trả về. Trả luôn nội dung trang, kể cả khi hết giờ.",
                 "inputSchema": {"type": "object", "properties": {"pageId": {"type": "integer"}, **_CHO}, "required": ["pageId"]}},
    "lam_loat": {"description": "Làm liền nhiều thao tác trong một lần gọi rồi trả nội dung trang sau cùng. Nhanh hơn nhiều so với gọi từng cái: đã biết các bước kế tiếp thì gộp. "
                                "Chỉ chỗ bấm bằng nut (tên đúng như trong take_snapshot, app tự đợi tối đa 10 giây cho nó hiện ra) hoặc uid. Bước nào lỗi thì dừng ở đó.",
                 "inputSchema": {"type": "object", "required": ["pageId", "buoc"], "properties": {"pageId": {"type": "integer"}, "buoc": {
                     "type": "array", "minItems": 1, "items": {"type": "object", "required": ["cong_cu"], "properties": {
                         "cong_cu": {"type": "string", "enum": list(LOAT)},
                         "nut": {"type": "string", "description": "Tên nút, ô nhập, mục cần bấm hoặc điền"},
                         "vai": {"type": "string", "description": "button, radio, menuitem, textbox…: thêm khi nhiều chỗ trùng tên"},
                         "uid": {"type": "string"}, "value": {"type": "string", "description": "Cho fill"},
                         "key": {"type": "string", "description": "Cho press_key"},
                         "text": {"type": ["array", "string"], "items": {"type": "string"}, "description": "wait_for: các chữ cần chờ. type_text: chữ cần gõ"},
                         "mat": _CHO["mat"], "timeout": _CHO["timeout"]}}}}}},
}


def hoc(chu: str):
    """Nhớ chữ của từng nút trong bản chụp trang vừa đưa cho AI."""
    for uid, vai, ten, duoi in DONG.findall(chu):
        nut[uid] = "ô nhập" if vai in O_NHAP else ten
        if vai == "RootWebArea":
            url = re.search(r'url="([^"]*)"', duoi)
            trang.update(ten=ten, url=url[1] if url else "")


def rut_gon(chu: str) -> str:
    """Bớt phần thừa của bản chụp trang cho đỡ tốn lượt: địa chỉ của phần tử đã có tên, mô tả ẩn quá dài, dòng trống, chữ lặp lại tên nút ngay trên. Chữ trên trang giữ nguyên."""
    truoc = None

    def dong(m):
        nonlocal truoc
        _, vai, ten, duoi = m.groups()
        if vai == "LineBreak" or not vai and (ten or "").strip() in ("", truoc):
            truoc = None
            return "\0"
        truoc = ten.strip() if vai and ten else None
        if not ten or vai == "RootWebArea":
            return m[0]
        gon = re.sub(r' url="[^"]*"', "", re.sub(r'( description="(?:[^"\\]|\\.){100})(?:[^"\\]|\\.)+"', r'\1…"', duoi))
        return m[0][:len(m[0]) - len(duoi)] + gon
    return re.sub(r"\0\n?", "", DONG.sub(dong, chu))


def thu_khung(chu: str) -> str:
    """Trang dài: chỉ đưa nút, ô nhập, đề mục, trạng thái; phần đọc thì để AI tự tìm bằng `tim`."""
    if len(chu) <= DAI:
        return chu
    an = 0

    def dong(m):
        nonlocal an
        if m[2] and m[2] not in ("link", "image", "generic"):
            return m[0]
        an += 1
        return "\0"
    return re.sub(r"\0\n?", "", DONG.sub(dong, chu)).rstrip("\n") + (
        f"\n[Trang dài nên app chỉ đưa nút, ô nhập, đề mục; đã ẩn {an} link, ảnh, đoạn chữ. "
        'Cần phần nào thì gọi take_snapshot với tim="chữ cần tìm" (regex; tim=" link " hay tim=" image " cũng được).]')


def tim_trong(chu: str, mau: str) -> str:
    """Các dòng khớp kèm hai dòng quanh đó, bằng cách tìm của regex, không phân biệt hoa thường."""
    try:
        tim = re.compile(mau, re.I)
    except re.error:
        tim = re.compile(re.escape(mau), re.I)
    ds = chu.split("\n")
    khop = [i for i, d in enumerate(ds) if tim.search(d)]
    if not khop:
        return f"Không thấy “{mau}” trên trang."
    ra, dai, cuoi = [], 0, -1
    for i in khop:
        for j in range(max(cuoi + 1, i - 2), min(len(ds), i + 3)):
            if ra and j > cuoi + 1:
                ra.append("…")
            ra.append(ds[j])
            dai, cuoi = dai + len(ds[j]) + 3, j
        if dai > DAI // 2:
            break
    return "\n".join(ra) + (f"\n[Có {len(khop)} dòng khớp, mới đưa phần đầu. Tìm cụ thể hơn.]" if i != khop[-1] else "")


def _ra(tin: dict):
    with _khoa_ra:
        sys.stdout.write(json.dumps(tin, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def _vao(node, tin: dict):
    with _khoa_vao:
        node.stdin.write(json.dumps(tin, ensure_ascii=False) + "\n")
        node.stdin.flush()


def _nghe(kq: dict) -> str:
    """Chữ trong kết quả của bộ công cụ; nhớ luôn tên nút và việc có tab mới mở."""
    chu = "\n".join(str(c.get("text") or "") for c in kq.get("content") or [])
    hoc(chu)
    if "## Opened pages" in chu:
        _tab_link.set()
    return chu


def _doc_node(node):
    for dong in node.stdout:
        try:
            tin = json.loads(dong)
        except ValueError:
            continue
        if tin.get("id") in _rieng:
            _rieng.pop(tin["id"]).put(tin)
            continue
        pt = _goi.pop(tin.get("id"), None) if "method" not in tin else None
        kq = tin.get("result") or {}
        if pt == "tools/list":
            kq["tools"] = [t for t in kq.get("tools") or [] if t.get("name") in CHO and t["name"] not in CUA_APP] + [
                {"name": ten, **t} for ten, t in CUA_APP.items() if ten in CHO]
            for t in kq["tools"]:
                if t["name"] == "take_snapshot":
                    ts = t["inputSchema"]["properties"]
                    ts.pop("verbose", None)
                    ts["tim"] = {"type": "string", "description": "Chỉ lấy các dòng có chữ này (regex, không phân biệt hoa thường), kèm vài dòng quanh đó. "
                                 "Dùng khi trang dài hoặc đã biết cần gì. Bản chụp thường không có địa chỉ link: cần thì tìm với url=, ví dụ url=.*bao-gia"}
        elif pt == "tools/call":
            tim = _tim.pop(tin.get("id"), "")
            _nghe(kq)
            for c in kq.get("content") or []:
                if c.get("type") == "text":
                    gon = c["text"] if "url=" in tim else rut_gon(c["text"])
                    c["text"] = tim_trong(gon, tim) if tim and "uid=" in gon else thu_khung(gon)
        _ra(tin)
    os._exit(0)  # bộ công cụ đã tắt


def _goi_node(node, ten: str, ts: dict) -> tuple[str, bool]:
    ma, tra = f"app-{uuid.uuid4().hex}", queue.Queue()
    _rieng[ma] = tra
    _vao(node, {"jsonrpc": "2.0", "id": ma, "method": "tools/call", "params": {"name": ten, "arguments": ts}})
    kq = tra.get(timeout=90).get("result") or {"isError": True}
    return _nghe(kq), bool(kq.get("isError"))


def _hoi_node(node, ten: str, **ts) -> str:
    return _goi_node(node, ten, ts)[0]


def _mo_tab(node) -> int:
    """Nhờ app mở tab trống rồi tìm số tab trong bộ công cụ."""
    dau = uuid.uuid4().hex
    _goi_app("/api/noi-bo/xin-quyen", {"tool_name": "dung_chrome", "input": {"cong_cu": "mo_tab", "dau": dau}})
    for _ in range(50):
        so = re.search(rf"^(\d+): .*{dau}", _hoi_node(node, "list_pages"), re.M)
        if so:
            return int(so[1])
        time.sleep(0.1)
    raise RuntimeError("Chưa mở được tab mới trong trình duyệt riêng. Thử lại sau.")


def _con_lam():
    if getattr(_luong, "ma", None) in _huy:
        raise RuntimeError("Đã dừng, các thao tác còn lại không làm.")


def _xin(ten: str, ts: dict):
    """Hỏi app trước mỗi thao tác, kể cả từng bước trong lam_loat."""
    _con_lam()
    if ten not in CHO:
        raise PermissionError("Không có công cụ này.")
    kq = _goi_app("/api/noi-bo/xin-quyen", {"tool_name": "dung_chrome", "input": {
        "cong_cu": ten, "tham_so": ts, "nut": nut.get(str(ts.get("uid") or ""), ""), "trang": trang, "da_dien": da_dien[-3:]}})
    if not kq.get("cho_phep"):
        raise PermissionError(kq.get("ly_do") or "Người dùng đã từ chối.")
    _con_lam()  # có thể đã dừng trong lúc chờ người dùng trả lời


def _nho_da_dien(ten: str, ts: dict):
    if ten in ("fill", "type_text"):
        da_dien.append(str(ts.get("value") or ts.get("text") or "")[:1500])
    elif ten == "fill_form":
        da_dien.extend(str(x.get("value") or "")[:1500] for x in ts.get("elements") or [] if isinstance(x, dict))


def _chup(node, ts: dict) -> str:
    _con_lam()
    return _hoi_node(node, "take_snapshot", **{k: ts[k] for k in ("pageId",) if k in ts})


def _gon(chu: str) -> str:
    return thu_khung(rut_gon(chu))


def _cho(node, ts: dict) -> tuple[bool, str]:
    co, mat = ([x] if isinstance(x, str) else x or [] for x in (ts.get("text"), ts.get("mat")))
    if not co and not mat:
        raise ValueError("Thiếu chữ cần chờ: ghi text hoặc mat.")
    het = time.monotonic() + min(int(ts.get("timeout") or 30_000), 120_000) / 1000
    lien = hong = 0
    while True:
        chu = _chup(node, ts)
        hong = 0 if "uid=" in chu else hong + 1  # đang chuyển trang thì chụp hụt một hai lần
        if hong > 3:
            raise RuntimeError(chu)
        lien = lien + 1 if not hong and (not co or any(x in chu for x in co)) and not any(x in chu for x in mat) else 0
        if lien > (2 if mat else 0):  # chữ báo đang chạy có khi hiện chậm sau cú bấm: hết hẳn mới tính
            return True, chu
        if time.monotonic() > het:
            return False, chu
        time.sleep(0.5)


def _tim_nut(node, ts: dict, ten: str, vai: str, bam: bool) -> str:
    """uid của phần tử có đúng tên này; chưa hiện hay còn mờ thì đợi. Trùng tên thì không đoán."""
    chuan = lambda s: " ".join(re.sub(r"\\(.)", r"\1", s).split()).casefold()
    het = time.monotonic() + 10
    while True:
        khop = [(uid, v, duoi) for uid, v, t, duoi in DONG.findall(_chup(node, ts)) if v and chuan(t) == chuan(ten) and vai in ("", v)]
        dung = [x for x in khop if not bam or not re.search(r"\bdisabled\b", x[2])]
        if len(dung) == 1:
            return dung[0][0]
        if dung:
            raise ValueError(f"có {len(dung)} chỗ cùng tên này: {', '.join(f'uid={u} {v}' for u, v, _ in dung[:8])}. Ghi thêm vai hoặc dùng uid.")
        if time.monotonic() > het:
            raise ValueError("nút đang mờ, chưa bấm được." if khop else "không thấy chỗ nào tên như vậy trên trang.")
        time.sleep(0.3)


def _lam_loat(node, ts: dict) -> str:
    xong, loi = 0, ""
    for b in ts.get("buoc") or []:
        b = {**b, **({"pageId": ts["pageId"]} if "pageId" in ts else {})}
        ten, ten_nut, vai = str(b.pop("cong_cu", "")), str(b.pop("nut", "") or ""), str(b.pop("vai", "") or "")
        try:
            if ten not in LOAT:
                raise PermissionError(f"chỉ gộp được {', '.join(LOAT)}.")
            if ten_nut:
                b["uid"] = _tim_nut(node, b, ten_nut, vai, ten == "click")
            _xin(ten, b)
            if ten == "wait_for":
                if not _cho(node, b)[0]:
                    raise TimeoutError("hết giờ mà trang chưa tới lúc cần chờ.")
            else:
                _nho_da_dien(ten, b)
                chu, hong = _goi_node(node, ten, b)
                if hong:
                    raise RuntimeError(chu)
        except Exception as e:
            loi = f"Dừng ở bước {xong + 1} ({ten}{f' “{ten_nut}”' if ten_nut else ''}): {e or 'trình duyệt riêng không trả lời.'}\n"
            break
        xong += 1
    chu = f"Đã làm xong {xong} bước.\n{loi}{_gon(_hoi_node(node, 'take_snapshot', **{k: ts[k] for k in ('pageId',) if k in ts}))}"
    if loi:
        raise RuntimeError(chu)
    return chu


def _tu_lam(node, ten: str, ts: dict) -> str | None:
    """Việc app làm thay bộ công cụ; None thì chuyển nguyên cho nó."""
    if ten == "wait_for":
        duoc, chu = _cho(node, ts)
        return ("" if duoc else f"Hết giờ mà chưa thấy trang tới lúc cần chờ ({json.dumps({k: ts[k] for k in ('text', 'mat') if ts.get(k)}, ensure_ascii=False)}). Trang lúc này:\n") + _gon(chu)
    if ten == "lam_loat":
        return _lam_loat(node, ts)
    if ten in ("new_page", "navigate_page"):
        dau = ""
        if ten == "new_page":
            ts = {"pageId": _mo_tab(node), "type": "url", "url": ts.get("url")}
            dau = f"Tab của bạn: pageId={ts['pageId']}\n"
        chu, hong = _goi_node(node, "navigate_page", ts)
        if hong:
            raise RuntimeError(dau + chu)
        return dau + chu + "\n" + _gon(_chup(node, ts))
    return None


def _goi_cong_cu(node, tin: dict):
    p = tin.get("params") or {}
    ten, ts = str(p.get("name") or ""), p.get("arguments") or {}
    _luong.ma = tin["id"]
    try:
        if ten != "lam_loat" or ten not in CHO:
            _xin(ten, ts)
        chu = _tu_lam(node, ten, ts)
        if ten == "take_screenshot" and _tab_link.is_set() and ts.get("pageId"):  # tab khuất thì chụp bị treo
            _goi_app("/api/noi-bo/xin-quyen", {"tool_name": "dung_chrome", "input": {"cong_cu": "chon_tab"}})
            _hoi_node(node, "select_page", pageId=ts["pageId"], bringToFront=True)
    except Exception as e:
        return _ra({"jsonrpc": "2.0", "id": tin["id"], "result": {"content": [{"type": "text", "text": str(e) or "Trình duyệt riêng không trả lời."}], "isError": True}})
    if chu is not None:
        return _ra({"jsonrpc": "2.0", "id": tin["id"], "result": {"content": [{"type": "text", "text": chu}]}})
    _nho_da_dien(ten, ts)
    ts.pop("bringToFront", None)  # đưa tab ra trước thì Chrome giành bàn phím của người dùng
    if ten == "take_snapshot":
        ts.pop("verbose", None)
        _tim[tin["id"]] = str(ts.pop("tim", None) or "")
    _vao(node, tin)


def main():
    node = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    threading.Thread(target=_doc_node, args=(node,), daemon=True).start()
    for dong in sys.stdin:
        try:
            tin = json.loads(dong)
        except ValueError:
            continue
        pt = tin.get("method")
        if pt == "initialize":  # thư mục được đọc ghi do app đặt, không theo AI khai
            ((tin.get("params") or {}).get("capabilities") or {}).pop("roots", None)
        elif pt == "notifications/cancelled":
            _huy.add((tin.get("params") or {}).get("requestId"))
        if pt and tin.get("id") is not None:
            _goi[tin["id"]] = pt
        if pt == "tools/call":  # chờ người dùng bấm có thể lâu: không chặn các tin khác
            threading.Thread(target=_goi_cong_cu, args=(node, tin), daemon=True).start()
        else:
            _vao(node, tin)
    node.kill()


if __name__ == "__main__":
    main()
