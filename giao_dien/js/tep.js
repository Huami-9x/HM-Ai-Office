// Tệp đội làm ra: xem ảnh, video ngay trong chat và báo cáo, bấm tên để mở tệp hay thư mục (p_tep.py).
// Điện thoại lấy tệp từng khúc: máy trung gian Cloudflare không chuyển Range nên thẻ video không tự tải được.
import { html, useEffect, useRef, useState } from "../thu-vien/preact-htm.module.js";
import { BT } from "./tien-ich.js";

export const LA_DT = !["127.0.0.1", "localhost", undefined].includes(globalThis.location?.hostname);  // undefined: bài kiểm chạy bằng node
const TOI_DA_DT = 300e6;  // cả tệp nằm trong bộ nhớ điện thoại

// t: {duong, ten, loai, co, tep: bản ảnh app giữ}; cach: "mo" | "thu_muc" mở trên máy tính, bỏ trống thì xem trong app. app.js nhận sự kiện này.
export const mo_tep = (t, cach) => window.dispatchEvent(new CustomEvent("mo-tep", { detail: { t, cach } }));
export const co_tep = (n) => { const [chia, dv] = n >= 1e9 ? [1e9, "GB"] : n >= 1e6 ? [1e6, "MB"] : [1e3, "KB"];
  return `${(n / chia).toLocaleString("vi-VN", { maximumFractionDigits: dv === "KB" ? 0 : 1 })} ${dv}`; };
const nguon = (t) => t.tep ? "/anh/" + t.tep : "/tep?d=" + encodeURIComponent(t.duong);
export const la_anh = (t) => !t.loai || t.loai === "anh";
const la_phim = (t) => t.loai === "video" || t.loai === "tieng";

async function tai_tep(t, bao, signal) {
  if (t.co > TOI_DA_DT) throw new Error(`Tệp ${co_tep(t.co)} quá lớn để tải về điện thoại. Hãy mở trên máy tính.`);
  const khuc = [];
  for (let da = 0, tong = -1; ;) {
    const r = await fetch(`/tep?d=${encodeURIComponent(t.duong)}&tu=${da}`, { signal });
    if (!r.ok) throw new Error(r.status === 404 ? "Tệp không còn ở chỗ cũ." : "Không tải được. Kiểm tra máy tính đang bật và app đang mở.");
    const co = Number(r.headers.get("X-Tong")), b = await r.blob();
    if (tong >= 0 && co !== tong) throw new Error("Tệp vừa được sửa trong lúc tải. Hãy bấm lại.");
    tong = co; khuc.push(b); da += b.size; bao(Math.round(da / (tong || 1) * 100));
    if (da >= tong || !b.size) return new Blob(khuc, { type: r.headers.get("Content-Type") });
  }
}

// [phần trăm hoặc null, câu lỗi, hàm tải]: rời màn hình thì dừng tải
function dung_tai(t, xong) {
  const [pt, dat_pt] = useState(null), [loi, dat_loi] = useState(""), dung = useRef(null);
  useEffect(() => () => dung.current && dung.current.abort(), []);
  return [pt, loi, async () => {
    dung.current = new AbortController(); dat_loi(""); dat_pt(0);
    try { xong(await tai_tep(t, dat_pt, dung.current.signal)); } catch (e) { if (e.name !== "AbortError") dat_loi(e.message || "Không tải được."); }
    dat_pt(null);
  }];
}

export function PhatTep({ t }) {
  const [src, dat_src] = useState(LA_DT ? "" : nguon(t)), [hong, dat_hong] = useState(false);
  const [pt, loi, tai] = dung_tai(t, (b) => dat_src(URL.createObjectURL(b)));
  useEffect(() => () => src.startsWith("blob:") && URL.revokeObjectURL(src), [src]);
  if (hong) return html`<p class="ghi-chu">Không phát được tệp này trong app${LA_DT ? "" : ". Bấm Mở để xem bằng chương trình trên máy"}.</p>`;
  if (!src) return html`<button class=${"o-phat " + t.loai} disabled=${pt !== null} onClick=${tai}><i aria-hidden="true">▶</i>
    <span>${pt !== null ? `Đang tải ${pt}%` : (t.loai === "video" ? "Xem video" : "Nghe") + ` · ${co_tep(t.co)}`}</span></button>${loi && html`<p class="ghi-chu">${loi}</p>`}`;
  return html`<${t.loai === "video" ? "video" : "audio"} controls playsinline autoplay=${LA_DT} preload="metadata" src=${src} aria-label=${t.ten} onError=${() => dat_hong(true)} />`;
}

export function NutTai({ t }) {
  const [pt, loi, tai] = dung_tai(t, (b) => {
    const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = t.ten; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  });
  return html`<button class="nut nho" disabled=${pt !== null} onClick=${tai}>${pt !== null ? `Đang tải ${pt}%` : "Tải về"}</button>${loi && html`<small class="loi-tai">${loi}</small>`}`;
}

const thu_muc_cua = (duong) => duong.includes("/") ? duong.slice(0, duong.lastIndexOf("/")) : "thư mục dự án";
// trong_o: nằm ngay dưới ô xem, điện thoại khỏi cần thêm nút Xem
export const DongTep = ({ t, trong_o }) => html`<div class="dong-tep"><span class="ten-tep"><button class="nut-chu" onClick=${() => mo_tep(t)}>${t.loai === "thu_muc" ? BT.thu_muc : ""}${t.ten}</button>
    <small>${t.loai === "thu_muc" ? "Thư mục" : co_tep(t.co)}${t.duong !== "." && ` · ở ${thu_muc_cua(t.duong)}`}</small></span>
  ${LA_DT ? (t.loai === "tep" ? html`<${NutTai} t=${t} />` : !trong_o && html`<button class="nut nho" onClick=${() => mo_tep(t)}>Xem</button>`)
    : html`<button class="nut nho" onClick=${() => mo_tep(t, "mo")}>Mở</button>${t.loai !== "thu_muc" && html`<button class="nut nho" onClick=${() => mo_tep(t, "thu_muc")}>Thư mục</button>`}`}</div>`;

const O = ({ t }) => la_anh(t) ? html`<button class="o-anh" title="Bấm để xem lớn" onClick=${() => mo_tep(t)}><img src=${nguon(t)} alt=${t.ten} loading="lazy" /></button>` : html`<${PhatTep} t=${t} />`;

// Trong chat: ảnh, video, tiếng xem tại chỗ, bấm tên để xem lớn.
export const XemTep = ({ ds }) => ds.length > 0 && html`<div class="luoi-tep">${ds.map((t) => html`<div key=${t.duong || t.tep} class="o-tep"><${O} t=${t} />
  <button class="nut-chu" onClick=${() => mo_tep(t)}>${t.ten}</button></div>`)}</div>`;

// Trong báo cáo: ô xem kèm nút mở ngay bên dưới, rồi tới tài liệu và thư mục.
export const SanPham = ({ ds }) => {
  const xem = ds.filter((t) => la_anh(t) || la_phim(t)), khac = ds.filter((t) => !xem.includes(t));
  return html`${xem.length > 0 && html`<div class="luoi-tep lon">${xem.map((t) => html`<div key=${t.duong} class="o-tep"><${O} t=${t} /><${DongTep} t=${t} trong_o=${true} /></div>`)}</div>`}
    ${khac.map((t) => html`<${DongTep} key=${t.duong} t=${t} />`)}`;
};
