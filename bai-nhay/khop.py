"""Đổi vị trí các điểm trên người (từ video hay từ khung xương FBX, BVH) thành góc xoay từng khớp của hình nộm.
Trục: x về bên trái của người, y lên trên, z về phía trước mặt. Quaternion viết [w, x, y, z]."""
import numpy as np

# Tên khớp: (khớp cha, chỗ gắn tính từ sàn). Đúng tỉ lệ nhân vật trong app, xem Character.tsx và nhan-vat.tsx.
KHOP = {
    "than": (None, (0, 0.4, 0)), "dau": ("than", (0, 0.93, 0)),
    "tay_tren.L": ("than", (0.195, 0.83, 0)), "tay_duoi.L": ("tay_tren.L", (0.195, 0.69, 0)),
    "tay_tren.R": ("than", (-0.195, 0.83, 0)), "tay_duoi.R": ("tay_tren.R", (-0.195, 0.69, 0)),
    "dui.L": ("than", (0.088, 0.4, 0)), "cang.L": ("dui.L", (0.088, 0.22, 0)),
    "dui.R": ("than", (-0.088, 0.4, 0)), "cang.R": ("dui.R", (-0.088, 0.22, 0)),
}
BAN_TAY, GOT, BAN_KINH_DAU = 0.16, 0.22, 0.36
TINH = np.array([0.0, -1.0, 0.0])


def nhan(a, b):
    w, x, y, z = a
    p, q, r, s = b
    return np.array([w * p - x * q - y * r - z * s, w * q + x * p + y * s - z * r, w * r - x * s + y * p + z * q, w * s + x * r - y * q + z * p])


def nguoc(q):
    return q * (1, -1, -1, -1)


def xoay(q, v):
    return nhan(nhan(q, np.array([0, *v])), nguoc(q))[1:]


def don_vi(v):
    return v / max(np.linalg.norm(v), 1e-9)


def ngan_nhat(a, b):
    """Phép xoay ngắn nhất đưa hướng a về hướng b."""
    a, b = don_vi(a), don_vi(b)
    q = np.array([1 + a @ b, *np.cross(a, b)])
    return don_vi(q) if np.linalg.norm(q) > 1e-6 else np.array([0, *don_vi(np.cross(a, (0.3, 0.1, 1)))])


def tu_truc(x, y, z):
    """Quaternion của khung có ba trục x, y, z vuông góc nhau."""
    m = np.stack([x, y, z], 1)
    k = [1 + m[0, 0] + m[1, 1] + m[2, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], 1 - m[0, 0] + m[1, 1] - m[2, 2], 1 - m[0, 0] - m[1, 1] + m[2, 2]]
    i = int(np.argmax(k))
    a, b, c = m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]
    d, e, f = m[0, 1] + m[1, 0], m[0, 2] + m[2, 0], m[1, 2] + m[2, 1]
    return don_vi(np.array([[k[0], a, b, c], [a, k[1], d, e], [b, d, k[2], f], [c, e, f, k[3]]][i]))


def khung_huong(y, z):
    """Khung có trục y cho trước, trục z gần hướng z nhất."""
    y = don_vi(y)
    z = don_vi(z - (z @ y) * y)
    return tu_truc(np.cross(y, z), y, z)


def lam_muot(p, do_rong):
    """Lọc rung theo thời gian. p: [khung, điểm, 3]."""
    n = int(np.ceil(do_rong * 3))
    g = np.exp(-0.5 * (np.arange(-n, n + 1) / do_rong) ** 2)
    day = np.concatenate([np.repeat(p[:1], n, 0), p, np.repeat(p[-1:], n, 0)])
    return np.stack([np.tensordot(g / g.sum(), day[i:i + 2 * n + 1], 1) for i in range(len(p))])


def tu_the(rieng, doi):
    """Từ góc riêng từng khớp ra vị trí khớp và hướng của khớp trong phòng."""
    vt, huong = {}, {}
    for ten, (cha, goc) in KHOP.items():
        huong[ten] = rieng[ten] if cha is None else nhan(huong[cha], rieng[ten])
        vt[ten] = np.array(goc) + doi if cha is None else vt[cha] + xoay(huong[cha], np.array(goc) - KHOP[cha][1])
    return vt, huong


def ban_chan(rieng, ben):
    vt, huong = tu_the(rieng, np.zeros(3))
    return vt[f"cang.{ben}"] + xoay(huong[f"cang.{ben}"], TINH * GOT)


def tranh_dau(huong_than, rieng_dau, d1, d2):
    """Đầu nhân vật to, tay ngắn: tay chạm vào đầu thì đẩy dần cánh tay ra ngoài."""
    ben, vai = d1[3], np.array([0.195 * d1[3], 0.83, 0])
    a, b = xoay(nguoc(huong_than), d1[:3]), xoay(nguoc(huong_than), d2)
    tam_dau = KHOP["dau"][1] + xoay(rieng_dau, (0, 0.27, 0))
    for _ in range(24):
        khuyu = vai + a * 0.14
        if min(np.linalg.norm(khuyu + b * k * BAN_TAY - tam_dau) for k in (0.5, 1)) > BAN_KINH_DAU:
            break
        a, b = don_vi(a + (0.12 * ben, 0, 0.03)), don_vi(b + (0.12 * ben, 0, 0.05))
    return xoay(huong_than, a), xoay(huong_than, b)


def chuyen(diem, fps, co_chan=True):
    """diem: từ tên điểm ra mảng [khung, 3]. Trả về danh sách khung {khớp: góc riêng, 'doi': dời thân}."""
    ten = list(diem)
    p = lam_muot(np.stack([diem[t] for t in ten], 1), fps * 0.045)
    d = {t: p[:, i] for i, t in enumerate(ten)}
    ra, truoc = [], {}
    for i in range(len(p)):
        g = {t: d[t][i] for t in ten}
        doc = (g["vai.L"] + g["vai.R"]) / 2 - (g["hong.L"] + g["hong.R"]) / 2
        ngang = 0.65 * don_vi(g["vai.L"] - g["vai.R"]) + 0.35 * don_vi(g["hong.L"] - g["hong.R"])
        than = khung_huong(doc, np.cross(ngang, doc))
        truoc_mat, tai = g["mui"] - (g["tai.L"] + g["tai.R"]) / 2, don_vi(g["tai.L"] - g["tai.R"])
        # Mũi thấp hơn tai một chút khi nhìn thẳng.
        dau = khung_huong(np.cross(don_vi(truoc_mat), tai), truoc_mat + (0, 0.25 * np.linalg.norm(truoc_mat), 0))
        rieng_dau = nhan(nguoc(than), dau)
        rieng_dau = don_vi(np.array([1, 0, 0, 0]) * 0.35 + rieng_dau * (1 if rieng_dau[0] >= 0 else -1) * 0.65)
        huong = {"than": than}
        for b, s in (("L", 1), ("R", -1)):
            d1, d2 = don_vi(g[f"khuyu.{b}"] - g[f"vai.{b}"]), don_vi(g[f"co_tay.{b}"] - g[f"khuyu.{b}"])
            d1, d2 = tranh_dau(than, rieng_dau, np.array([*d1, s]), d2)
            for ten_khop, h in ((f"tay_tren.{b}", d1), (f"tay_duoi.{b}", d2)):
                cu = truoc.get(ten_khop, than)  # nối tiếp khung trước để cánh tay không tự xoắn
                huong[ten_khop] = truoc[ten_khop] = nhan(ngan_nhat(xoay(cu, TINH), h), cu)
            if co_chan:
                mui_chan = g[f"mui_chan.{b}"] - g[f"got.{b}"]
                truoc_dui = xoay(than, (0, 0, 1)) + don_vi(mui_chan * (1, 0, 1))
                huong[f"dui.{b}"] = khung_huong(g[f"hong.{b}"] - g[f"goi.{b}"], truoc_dui)
                huong[f"cang.{b}"] = khung_huong(g[f"goi.{b}"] - g[f"co_chan.{b}"], don_vi(mui_chan * (1, 0, 1)) + 0.3 * truoc_dui)
            else:
                nghieng = 0.2 * s
                huong[f"dui.{b}"] = huong[f"cang.{b}"] = np.array([np.cos(nghieng / 2), 0, 0, np.sin(nghieng / 2)])
        rieng = {t: huong[t] if KHOP[t][0] is None else nhan(nguoc(huong[KHOP[t][0]]), huong[t]) for t in KHOP if t != "dau"}
        rieng["dau"] = rieng_dau
        ra.append(rieng)
    bay = d["bay"][:, 1] if "bay" in d else np.zeros(len(p))
    return dat_len_san(ra, bay)


def dat_len_san(khung, bay):
    """Bàn chân thấp nhất chạm sàn (cộng độ cao đang nhảy lên), và chân trụ không trượt."""
    doi, tru, cho_tru = np.zeros(3), None, None
    cho = []
    for rieng, cao in zip(khung, bay):
        chan = {b: ban_chan(rieng, b) for b in "LR"}
        ben = min(chan, key=lambda b: chan[b][1])
        if ben != tru:
            tru, cho_tru = ben, chan[ben] + doi
        doi = np.array([cho_tru[0] - chan[ben][0], 0, cho_tru[2] - chan[ben][2]])
        cho.append([doi[0], cao - chan[ben][1], doi[2]])
    cho = np.array(cho)
    # Không để đi lạc khỏi chỗ đứng: bỏ phần trôi chậm, rồi giữ trong 30 cm.
    cho[:, [0, 2]] -= lam_muot(cho[:, None, :], 25)[:, 0][:, [0, 2]]
    cho[:, [0, 2]] = np.clip(cho[:, [0, 2]], -0.3, 0.3)
    cho = lam_muot(cho[:, None, :], 1.2)[:, 0]
    return [{**r, "doi": c} for r, c in zip(khung, cho)]


def khep_vong(khung, so):
    """Trộn đoạn cuối về dáng đầu để lặp lại không bị giật."""
    n = len(khung)
    for i in range(so):
        k = (i + 1) / so
        k = k * k * (3 - 2 * k)
        a, b = khung[n - so + i], khung[0]
        for t in KHOP:
            a[t] = don_vi(a[t] * (1 - k) + b[t] * k * (1 if a[t] @ b[t] >= 0 else -1))
        a["doi"] = a["doi"] * (1 - k) + b["doi"] * k
    return khung
