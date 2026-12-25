// Sổ của Trợ lý: đã duyệt thay những gì, và lỗi của chính app gom lại để bạn báo người sửa.
import { html, useEffect, useState } from "../thu-vien/preact-htm.module.js";
import { Hop } from "./hop.js";
import { ngay_gio } from "./tien-ich.js";

const LOC = [["", "Tất cả"], [1, "Đã duyệt"], [0, "Để lại cho bạn"]];

function DaDuyet({ ds }) {
  const [loc, dat_loc] = useState("");
  const hien = ds.filter((x) => loc === "" || x.duoc === loc);
  if (!ds.length) return html`<p class="ghi-chu">Trợ lý chưa quyết thay thẻ nào. Gạt Tự duyệt sang mức Trợ lý thì khi bạn vắng 1 phút, Trợ lý mới đọc thẻ và quyết. Các lần trước bản này chỉ có trong khung chat của từng dự án.</p>`;
  return html`<div class="chon-che-do" role="group" aria-label="Lọc">${LOC.map(([ma, ten]) => html`<button key=${ten} class="nut nho" aria-pressed=${loc === ma} onClick=${() => dat_loc(ma)}>${ten} (${ma === "" ? ds.length : ds.filter((x) => x.duoc === ma).length})</button>`)}</div>
    <ul class="ds-so">${hien.map((x) => html`<li key=${x.id}>
      <div class="dau-so"><b>${x.ten}</b><span class=${"dau-quyet" + (x.duoc ? " duoc" : "")}>${x.duoc ? "Đã duyệt" : "Để lại cho bạn"}</span></div>
      <small>${ngay_gio(x.luc)} · ${x.phong}</small><p>${x.vi_sao}</p>
      ${x.chi_tiet && html`<details><summary>${x.loai === "quyen" ? "Xem lệnh" : "Xem nội dung"}</summary><pre>${x.chi_tiet}</pre></details>`}</li>`)}</ul>`;
}

function LoiApp({ so, tl, lenh }) {
  const [chep, dat_chep] = useState(""), bc = so.bao_cao;
  if (!so.loi.length && !bc) return html`<p class="ghi-chu">App chưa ghi nhận lỗi nào của chính nó.</p>`;
  const chep_bc = async () => { try { await navigator.clipboard.writeText(bc.chu); dat_chep("Đã chép. Dán vào tin nhắn cho người sửa app."); } catch (_) { dat_chep("Chưa chép được. Bôi đen phần dưới rồi bấm Ctrl+C."); } };
  return html`<p class="ghi-chu">App tự ghi khi chính nó gặp lỗi, đã bỏ tên dự án, đường dẫn và email. Không có gì tự gửi đi.</p>
    <div class="nhom-nut"><button class="nut chinh" disabled=${tl.ban || !so.loi.length} onClick=${() => { dat_chep(""); lenh("tro_ly_viet_bao_cao"); }}>${tl.ban ? "Trợ lý đang bận…" : bc ? "Viết báo cáo mới" : "Viết báo cáo"}</button>
      <span class="ghi-chu">${tl.ai ? `Tốn 1 lượt ${tl.ten_ai}.` : "Chưa chọn AI cho Trợ lý nên báo cáo chỉ có phần kỹ thuật."}</span></div>
    ${bc && html`<section class="bao-cao-loi" aria-label="Báo cáo gần nhất"><div class="dau-so"><b>Báo cáo lúc ${ngay_gio(bc.luc)}</b><button class="nut nho" onClick=${chep_bc}>Chép báo cáo</button></div>
      <p class="ghi-chu" role="status">${chep}</p><p class="ghi-chu">Đã lưu ở <code>${bc.tep}</code></p><pre>${bc.chu}</pre></section>`}
    <ul class="ds-so">${so.loi.map((x, i) => html`<li key=${i}>
      <div class="dau-so"><b>Lúc ${x.noi}</b><span class="dau-quyet">${x.lan} lần${x.bao ? " · đã báo" : ""}</span></div>
      <small>Gần nhất ${ngay_gio(x.cuoi)} · bản ${x.ban}</small><p>${x.chu}</p>
      ${x.cho && html`<details><summary>Chỗ trong code</summary><pre>${x.cho}</pre></details>`}</li>`)}</ul>`;
}

export function HopSoTroLy({ tt, lenh, muc, dong }) {
  const [xem, dat_xem] = useState(muc), [so, dat_so] = useState(null), tl = tt.tro_ly;
  useEffect(() => { lenh("tro_ly_so").then((kq) => kq.ok && dat_so(kq)); }, [tl.ban, tl.loi_moi, tt.the.length]);
  return html`<${Hop} tieu_de="Sổ của Trợ lý" dong=${dong} rong=${true}>
    <div class="chon-che-do" role="group" aria-label="Mục trong sổ">${[["duyet", "Đã duyệt thay"], ["loi", `Lỗi của app${tl.loi_moi ? ` (${tl.loi_moi} mới)` : ""}`]].map(([ma, ten]) =>
      html`<button key=${ma} class="nut" aria-pressed=${xem === ma} onClick=${() => dat_xem(ma)}>${ten}</button>`)}</div>
    ${!so ? html`<p class="ghi-chu">Đang mở sổ…</p>` : xem === "duyet" ? html`<${DaDuyet} ds=${so.duyet} />` : html`<${LoiApp} so=${so} tl=${tl} lenh=${lenh} />`}
  </${Hop}>`;
}
