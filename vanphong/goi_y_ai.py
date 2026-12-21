"""Gợi ý AI và model theo vai khi lập đội (người dùng duyệt bảng này 19/12/2026, xem docs/thiet-ke/GOI-Y-AI-THEO-VAI.md).

Chỉ là gợi ý: người dùng sửa được rồi mới bấm Lập đội. Không có Fable, không tự bật DeepSeek."""

from .cai_dat import TEN_AI
from .kien_thuc import slug

# nhóm vai: từ khóa không dấu trong chức danh. Nhóm đứng trước thắng.
TU_KHOA = (
    ("kiem", "kiem-thu kiem-tra kiem-duyet kiem-soat kiem-dinh soat-loi tester qa qc"),
    ("lap_trinh", "lap-trinh lap-trinh-vien developer dev backend full-stack ky-su-phan-mem ky-thuat"),
    ("nghien_cuu", "nghien-cuu phan-tich thu-thap du-lieu so-lieu bao-cao chien-luoc ke-toan tai-chinh"),
    ("viet", "viet bien-tap bien-kich copywriter noi-dung soan kich-ban quang-cao marketing cham-soc san-pham chuong-trinh dich"),
    ("giao_dien", "giao-dien thiet-ke hinh-anh do-hoa sang-tao frontend ui ux"),
)
# mỗi nhóm: (AI, chữ trong tên model, mức suy nghĩ, lý do), hợp nhất đứng đầu
BANG = {
    "lap_trinh": (("antigravity", "neon", "high", "Hợp việc code dài, để dành lượt Claude cho trưởng nhóm"),
                  ("claude", "sonnet", "medium", "Viết code chắc, nhẹ lượt hơn Opus"), ("codex", "", "", "Chuyên việc code")),
    "giao_dien": (("antigravity", "neon", "high", "Xem được ảnh chụp, để dành lượt Claude cho trưởng nhóm"),
                  ("claude", "sonnet", "medium", "Xem được ảnh chụp, nhẹ lượt hơn Opus"), ("codex", "", "", "Làm được phần giao diện")),
    "kiem": (("deepseek", "flash", "", "Giá rẻ"), ("codex", "", "", "Chuyên việc code"),
             ("antigravity", "hydrogen", "high", "Model nhẹ, đỡ tốn lượt"), ("claude", "sonnet", "medium", "Nhẹ lượt hơn Opus")),
    "viet": (("claude", "sonnet", "medium", "Lời văn tự nhiên, nhẹ lượt hơn Opus"), ("antigravity", "neon", "medium", "Viết tốt, để dành lượt Claude"),
             ("codex", "", "", "Viết được nội dung")),
    "nghien_cuu": (("antigravity", "neon", "medium", "Hợp việc đọc nhiều tài liệu, để dành lượt Claude"),
                   ("claude", "sonnet", "medium", "Phân tích kỹ, nhẹ lượt hơn Opus"), ("deepseek", "flash", "", "Giá rẻ khi phải đọc nhiều")),
    "khac": (("antigravity", "hydrogen", "medium", "Vai chung, dùng model nhẹ cho đỡ tốn lượt"),
             ("claude", "haiku", "", "Vai chung, dùng model nhẹ cho đỡ tốn lượt"), ("deepseek", "flash", "", "Giá rẻ")),
}


def nhom(vai: str) -> str:
    chu = f"-{slug(vai)}-"
    return next((n for n, tu in TU_KHOA if any(f"-{k}-" in chu for k in tu.split())), "khac")


TEN_NHOM = {"lap_trinh": "Lập trình", "giao_dien": "Giao diện, thiết kế", "kiem": "Kiểm thử, kiểm tra", "viet": "Viết, nội dung",
            "nghien_cuu": "Nghiên cứu, dữ liệu, báo cáo", "khac": "Vai khác"}


def bang_chu(duoc: list[str], vang, ds_mh: dict) -> str:
    """Bảng đã lọc theo AI còn dùng được, gửi kèm khi nhờ trưởng nhóm phân vai."""
    dong = []
    for n, bang in BANG.items():
        muc = []
        for ai, ten, nghi, ly_do in sorted((x for x in bang if x[0] in duoc), key=lambda x: x[0] in vang):
            m = _model(ds_mh.get(ai) or [], ten, nghi)
            muc.append(" ".join(x for x in (ai, m["mo_hinh"], m["muc_nghi"]) if x) + f" ({ly_do})")
        dong.append(f"- {TEN_NHOM[n]}: " + ("; ".join(muc) or ", ".join(duoc)))
    return "\n".join(dong)


def _model(ds: list[dict], ten: str, muc: str) -> dict:
    """Model có tên đó trong danh sách CLI trả về; không có thì để mặc định."""
    m = next((m for m in ds if ten and ten in m["ma"] and "orchestrator" not in m["ma"]), None)
    return {"mo_hinh": m["ma"] if m else "", "muc_nghi": muc if m and muc in [x["ma"] for x in m["muc"]] else ""}


def chon(doi: list[dict], duoc: list[str], ai_dung: list[str], vang, ds_mh: dict) -> list[dict]:
    """Điền ai, ai_du_phong, mo_hinh, muc_nghi, ly_do cho từng người.

    duoc: AI còn dùng được ngay (ít nhất một); ai_dung: mọi AI người dùng cho phép; vang: AI gần hết lượt; ds_mh: AI -> danh sách model."""
    dang_lam, kq = [], {}
    for i, p in sorted(enumerate(doi), key=lambda x: nhom(x[1]["vai"]) == "kiem"):  # người kiểm xếp sau cùng, để tránh AI của người làm
        n = nhom(p["vai"])
        bang = [x for x in BANG[n] if x[0] in ai_dung]
        bang += [(a, "", "", "AI còn lại trong dự án") for a in ai_dung if a not in [x[0] for x in bang]]
        xep = sorted((x for x in bang if x[0] in duoc), key=lambda x: (n == "kiem" and dang_lam.count(x[0]), x[0] in vang))
        ai, ten, muc, ly_do = xep[0]
        if n == "kiem":
            ly_do = ("Khác hãng với người làm nên soi lỗi khách quan hơn" if ai not in dang_lam else "Cùng hãng với người làm vì không còn AI khác")
        else:
            dang_lam.append(ai)
        if bang[0][0] not in duoc:
            ly_do += f" ({TEN_AI[bang[0][0]]} đang hết lượt hoặc chưa dùng được)"
        if ai == "deepseek":
            ly_do += ". Trả tiền theo token, 8–11h và 13–17h thứ Hai đến thứ Sáu đắt gấp đôi"
        kq[i] = {**p, "ai": ai, "ai_du_phong": xep[1][0] if len(xep) > 1 else "", **_model(ds_mh.get(ai) or [], ten, muc), "ly_do": ly_do}
    return [kq[i] for i in range(len(doi))]
