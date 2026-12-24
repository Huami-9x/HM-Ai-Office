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
_tab: dict = {}  # mã yêu cầu mở trang -> số tab vừa mở cho AI
_tim: dict = {}  # mã yêu cầu chụp trang -> chữ AI muốn tìm
nut: dict[str, str] = {}  # uid -> chữ trên nút
trang: dict = {}
da_dien: list[str] = []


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
            kq["tools"] = [t for t in kq.get("tools") or [] if t.get("name") in CHO]
            for t in kq["tools"]:
                if t["name"] == "take_snapshot":
                    ts = t["inputSchema"]["properties"]
                    ts.pop("verbose", None)
                    ts["tim"] = {"type": "string", "description": "Chỉ lấy các dòng có chữ này (regex, không phân biệt hoa thường), kèm vài dòng quanh đó. "
                                 "Dùng khi trang dài hoặc đã biết cần gì. Bản chụp thường không có địa chỉ link: cần thì tìm với url=, ví dụ url=.*bao-gia"}
        elif pt == "tools/call":
            tim = _tim.pop(tin.get("id"), "")
            chu = "\n".join(str(c.get("text") or "") for c in kq.get("content") or [])
            hoc(chu)
            if "## Opened pages" in chu:
                _tab_link.set()
            for c in kq.get("content") or []:
                if c.get("type") == "text":
                    gon = c["text"] if "url=" in tim else rut_gon(c["text"])
                    c["text"] = tim_trong(gon, tim) if tim and "uid=" in gon else thu_khung(gon)
            if tin.get("id") in _tab:
                kq["content"] = [{"type": "text", "text": f"Tab của bạn: pageId={_tab.pop(tin['id'])}"}, *(kq.get("content") or [])]
        _ra(tin)
    os._exit(0)  # bộ công cụ đã tắt


def _hoi_node(node, ten: str, **ts) -> str:
    ma, tra = f"app-{uuid.uuid4().hex}", queue.Queue()
    _rieng[ma] = tra
    _vao(node, {"jsonrpc": "2.0", "id": ma, "method": "tools/call", "params": {"name": ten, "arguments": ts}})
    return "\n".join(str(c.get("text") or "") for c in (tra.get(timeout=30).get("result") or {}).get("content") or [])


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


def _goi_cong_cu(node, tin: dict):
    p = tin.get("params") or {}
    ten, ts = str(p.get("name") or ""), p.get("arguments") or {}
    try:
        if ten not in CHO:
            raise PermissionError("Không có công cụ này.")
        kq = _goi_app("/api/noi-bo/xin-quyen", {"tool_name": "dung_chrome", "input": {
            "cong_cu": ten, "tham_so": ts, "nut": nut.get(str(ts.get("uid") or ""), ""), "trang": trang, "da_dien": da_dien[-3:]}})
        if not kq.get("cho_phep"):
            raise PermissionError(kq.get("ly_do") or "Người dùng đã từ chối.")
        if ten == "new_page":
            _tab[tin["id"]] = so = _mo_tab(node)
            tin = {**tin, "params": {"name": "navigate_page", "arguments": {"pageId": so, "type": "url", "url": ts.get("url")}}}
        elif ten == "take_screenshot" and _tab_link.is_set() and ts.get("pageId"):  # tab khuất thì chụp bị treo
            _goi_app("/api/noi-bo/xin-quyen", {"tool_name": "dung_chrome", "input": {"cong_cu": "chon_tab"}})
            _hoi_node(node, "select_page", pageId=ts["pageId"], bringToFront=True)
    except Exception as e:
        return _ra({"jsonrpc": "2.0", "id": tin["id"], "result": {"content": [{"type": "text", "text": str(e) or "Trình duyệt riêng không trả lời."}], "isError": True}})
    if ten in ("fill", "type_text"):
        da_dien.append(str(ts.get("value") or ts.get("text") or "")[:1500])
    elif ten == "fill_form":
        da_dien.extend(str(x.get("value") or "")[:1500] for x in ts.get("elements") or [] if isinstance(x, dict))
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
        if pt and tin.get("id") is not None:
            _goi[tin["id"]] = pt
        if pt == "tools/call":  # chờ người dùng bấm có thể lâu: không chặn các tin khác
            threading.Thread(target=_goi_cong_cu, args=(node, tin), daemon=True).start()
        else:
            _vao(node, tin)
    node.kill()


if __name__ == "__main__":
    main()
