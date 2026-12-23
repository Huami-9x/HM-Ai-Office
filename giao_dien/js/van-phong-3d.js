// Bố cục Văn phòng 3D: cảnh nằm trong khung giao_dien/van-phong-3d (nguồn ở nguon-3d). Trang này đưa đội thật vào, khung báo lại "bấm vào ai".
import { html, useEffect, useLayoutEffect, useRef, useState } from "../thu-vien/preact-htm.module.js";
import { ten_anh } from "./chibi.js";
import { dang_lam } from "./tien-ich.js";

const MAU_AI = { claude: "#F28C5E", antigravity: "#62AAFF", codex: "#4CC38A", deepseek: "#B3A1FF" };  // giống --mau-ai trong app.css
const VUA_XONG = 6;  // giây: ăn mừng rồi mới nghỉ

// Kho 42 nhân vật (dựng ở nguon-3d/nhan-vat.tsx, hình nhỏ ở anh-nv3d), chia theo phòng ban cho bảng chọn.
export const NHOM_NV3D = [
  ["Điều hành", ["tong-giam-doc-ceo", "giam-doc-cong-nghe-cto", "giam-doc-marketing-cmo", "giam-doc-tai-chinh-cfo", "giam-doc-van-hanh-coo", "giam-doc-kinh-doanh", "tro-ly-tong-giam-doc", "tro-ly-dieu-hanh", "tro-ly-ca-nhan"]],
  ["Công nghệ", ["quan-ly-du-an-it-pm", "lap-trinh-vien-full-stack", "thiet-ke-ui-ux", "kiem-thu-phan-mem-qa", "ky-su-du-lieu", "ky-su-ai", "ky-su-he-thong-devops"]],
  ["Marketing, sáng tạo", ["chuyen-vien-noi-dung", "thiet-ke-do-hoa", "quay-dung-video", "quan-tri-mang-xa-hoi", "chay-quang-cao-ads", "chuyen-vien-seo", "chuyen-vien-pr"]],
  ["Kinh doanh, khách hàng", ["chuyen-vien-kinh-doanh", "phan-tich-kinh-doanh", "phat-trien-doi-tac-bd", "quan-ly-san-tmdt", "tu-van-telesales", "cham-soc-khach-hang", "van-hanh-don-hang"]],
  ["Tài chính, pháp chế", ["ke-toan-tong-hop", "chuyen-vien-thue", "thu-quy", "phan-tich-dau-tu", "kiem-toan-noi-bo", "kiem-soat-rui-ro", "chuyen-vien-phap-che"]],
  ["Nhân sự, hành chính", ["quan-ly-nhan-su-hr", "chuyen-vien-tuyen-dung", "luong-thuong-phuc-loi", "dao-tao-phat-trien", "hanh-chinh-van-phong"]],
];
export const nv_3d = (t) => t.nv3d || ten_anh(t);  // chưa chọn thì theo ảnh đại diện
export const duong_nv3d = (ten) => `/tinh/anh-nv3d/${ten}.jpg`;

function tu_the(tt, t, nay) {
  if (t.trang_thai === "xin_quyen") return "cho";
  if (t.trang_thai === "loi") return "loi";
  if (["mat_ket_noi", "chua_ket_noi"].includes(t.trang_thai)) return "mat";
  if (t.dang_chay) return "lam";
  if (t.trang_thai === "cho_duyet" || tt.the.some((x) => x.nguoi === t.id)) return "cho";
  const cuoi = tt.luot_ngay.filter((x) => x.nguoi === t.id).at(-1);
  return cuoi && cuoi.trang_thai === "xong" && nay - cuoi.ket_thuc < VUA_XONG ? "xong" : "nghi";
}

// Chỉ gồm thứ cần để vẽ: không đưa nội dung chat, mã truy cập hay cài đặt vào khung.
export const doi_3d = (tt, nay = Date.now() / 1000) => tt.doi.map((t) => ({ ma: t.id, ten: t.ten, vai: t.vai || "", mau: MAU_AI[t.ai],
  tt: tu_the(tt, t, nay), lam: t.dang_chay ? dang_lam(tt, t).chu : "", nv: nv_3d(t) }));

export function CanhBaChieu({ tt, dang_chat, mo_chat, lenh }) {
  const khung = useRef(null), [san, dat_san] = useState(""), [, ve_lai] = useState(0);
  const { chuDe, loai } = document.documentElement.dataset;
  const src = `/tinh/van-phong-3d/index.html?chu_de=${chuDe}&loai=${loai}&anh_sang=${tt.giao_dien.anh_sang_3d}`;
  const doi = doi_3d(tt), goi = JSON.stringify(doi), do_dep = tt.giao_dien.do_dep_3d;
  useEffect(() => {  // Windows đổi sáng tối thì chu-de.js đổi <html> mà không qua trạng thái app
    const xem = new MutationObserver(() => ve_lai((n) => n + 1));
    xem.observe(document.documentElement, { attributeFilter: ["data-chu-de", "data-loai"] });
    return () => xem.disconnect();
  }, []);
  const gui_doi = () => khung.current.contentWindow.postMessage({ loai: "doi", doi, do_dep, chon: dang_chat || null }, location.origin);
  useLayoutEffect(() => {  // gắn ngay khi khung hiện: khung đã có sẵn trong bộ nhớ đệm báo sẵn sàng rất nhanh, nghe trễ là trống mãi
    const nhan = ({ source, origin, data }) => {
      if (source !== khung.current.contentWindow || origin !== location.origin) return;
      if (data.loai === "san_sang") { dat_san(src); gui_doi(); }
      else if (data.loai === "chon" && data.ma !== dang_chat) mo_chat(data.ma);
      else if (data.loai === "ve_van_phong") lenh("giao_dien", { bo_cuc: "van_phong" });
    };
    addEventListener("message", nhan);
    return () => removeEventListener("message", nhan);
  });
  useEffect(() => { if (san === src) gui_doi(); }, [san, src, goi, dang_chat, do_dep]);
  useEffect(() => {
    if (!doi.some((n) => n.tt === "xong")) return;
    const h = setTimeout(() => ve_lai((n) => n + 1), VUA_XONG * 1000);
    return () => clearTimeout(h);
  }, [goi]);
  // Bấm, gõ trong khung cũng là đang ngồi ở app: báo ra cửa sổ chính để Trợ lý không tưởng bạn đi vắng (app.js).
  const nghe = (e) => {
    const w = e.target.contentWindow;
    ["pointerdown", "keydown", "wheel"].forEach((x) => w.addEventListener(x, () => dispatchEvent(new Event(x)), { passive: true, capture: true }));
    // trình duyệt không tự đóng menu của trang chính khi bấm vào khung
    w.addEventListener("pointerdown", () => document.querySelectorAll(":popover-open").forEach((m) => m.hidePopover()), true);
  };
  return html`<div class="canh-3d">
    ${san !== src && html`<p class="dang-tai">Đang mở cảnh 3D…</p>`}
    <iframe key=${src} ref=${khung} src=${src} title="Văn phòng 3D" onLoad=${nghe}></iframe></div>`;
}
