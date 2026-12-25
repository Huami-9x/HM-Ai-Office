// Các thẻ cần người dùng quyết. Mỗi thẻ tự trả về một Khung; trang Văn phòng gom vào khối lớn (KhoiQuyet),
// trang khác thì khối đó bung ra giữa màn (KhuQuyen).
import { html, useEffect, useRef, useState } from "../thu-vien/preact-htm.module.js";
import { AnhVai } from "./chibi.js";
import { SoDoKeHoach } from "./so-do-viec.js";
import { mo_tep, SanPham } from "./tep.js";
import { ChonAI, chu_dep, sap_lua_chon, ten_nguoi } from "./tien-ich.js";

// Ảnh AI muốn bạn xem bằng mắt. Thẻ loại nào có t.anh cũng hiện. Bấm vào thì xem lớn.
export const DsAnhThe = ({ anh }) => html`<div class=${"anh-the" + (anh.length === 1 ? " mot" : "")} role="group" aria-label=${`${anh.length} ảnh để xem`} tabindex="0">
  ${anh.map((a) => html`<button key=${a.tep} title="Bấm để xem lớn" onClick=${() => mo_tep(a)}>
    <img src=${"/anh/" + a.tep} alt=${a.ten} loading="lazy" /><span>${a.ten}</span></button>`)}</div>`;

// hoi: câu hỏi lớn; ly: giải thích; phai: bảng trắng chi tiết; rong: bảng trắng nằm dưới, rộng hết khối; nut: các nút trả lời
function Khung({ t, tt, dong, hoi, ly, phai, rong, nut }) {
  const ai = tt.doi.find((x) => x.id === t.nguoi);
  const hanh_dong = html`<div class="nhom-nut hanh-dong">${nut}</div>`;
  return html`<section class=${"viec-quyet" + (rong ? " rong" : "")} aria-label=${hoi}>
    <div class="ben-trai">
      ${ai && html`<div class="ai-hoi"><${AnhVai} ...${ai} />${ai.ten} ${dong || "đang đợi bạn"}</div>`}
      <h2 class=${hoi.length > 60 ? "dai" : ""}>${hoi}</h2>
      ${ly && html`<p class="ly">${ly}</p>`}
      ${!rong && hanh_dong}
    </div>
    ${phai && html`<div class="tam">${phai}</div>`}
    ${t.anh && t.anh.length > 0 && html`<${DsAnhThe} anh=${t.anh} />`}
    ${rong && hanh_dong}
  </section>`;
}

const nut_tra = (t, lenh) => (chon, nhan, kieu = "") => html`<button class=${"nut " + kieu} onClick=${() => lenh("tra_loi_the", { id: t.id, chon })}>${nhan}</button>`;

function TheQuyen({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  const ly = tt.du_an.tu_duyet === 2 && t.khoa ? `Trợ lý không được duyệt thẻ này, chỉ bạn bấm được. Vì: ${t.khoa}.` : "";
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.ngan} ly=${ly} phai=${t.chi_tiet && html`<pre class="ds-tep">${t.chi_tiet}</pre>`}
    nut=${html`${nut("cho_phep", "Cho phép", "chinh")}${t.co_luon && nut("luon", t.nhan_luon || "Luôn cho phép")}${nut("tu_choi", "Từ chối", "nguy")}`} />`;
}

function TheTreo({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} dong="chưa trả lời" hoi=${t.chu} nut=${html`${nut("dung", "Dừng lượt này", "nguy")}${nut("cho", "Chờ thêm")}`} />`;
}

// Góp ý của người phản biện. Chỗ chưa thống nhất đứng trước, mỗi chỗ chọn một bên; không chọn thì giữ như kế hoạch.
function PhanBien({ pb, theo, dat_theo }) {
  const lech = pb.ds.filter((x) => x.lech), da = pb.ds.filter((x) => !x.lech);
  const chon = (x, co) => dat_theo(co ? [...theo, x.ma] : theo.filter((m) => m !== x.ma));
  return html`<div class="loi-kd"><b>Phản biện</b>
    ${lech.map((x) => html`<div key=${x.ma} class="loi-kd" role="group" aria-label=${x.vi_tri}>
      <b>${x.vi_tri}</b><p>${x.mo_ta}</p>
      <ul class="ghi-chu"><li><b>Người phản biện muốn đổi:</b> ${x.cach_sua || x.mo_ta}${x.xet && `. Lý do: ${x.xet}`}</li><li><b>${x.sua ? "Trưởng nhóm đã sửa" : "Trưởng nhóm giữ nguyên"}:</b> ${x.ly_do}</li></ul>
      <div class="nhom-nut chon-che-do">${[[false, "Giữ như kế hoạch"], [true, "Theo người phản biện"]].map(([co, nhan]) => html`<button class="nut nho" aria-pressed=${theo.includes(x.ma) === co}
        onClick=${() => chon(x, co)}>${nhan}</button>`)}</div></div>`)}
    ${da.length > 0 && html`<details><summary>${da.length} góp ý đã thống nhất</summary><ul>${da.map((x) => html`<li key=${x.ma}><b>${x.vi_tri}:</b> ${x.mo_ta}
      <span class="ghi-chu"> ${x.sua ? "Đã sửa" : "Giữ nguyên"}: ${x.ly_do}</span></li>`)}</ul></details>`}</div>`;
}

// Một người ôm nhiều việc lẽ ra làm được cùng lúc: bấm thì app thêm một người cùng vai và chia lại việc trên sơ đồ.
function ThieuNguoi({ t, x, tt, lenh }) {
  const [ai, dat_ai] = useState(x.ai), [dang, dat_dang] = useState(false), nguoi = tt.doi.find((y) => y.id === x.nguoi);
  const them = async () => { dat_dang(true); await lenh("kh_them_nguoi", { id: t.id, nguoi: x.nguoi, ai }); dat_dang(false); };
  return nguoi && html`<div class="thieu-nguoi"><p><b>${nguoi.ten} đang ôm ${x.viec} việc làm được cùng lúc,</b> nên phải làm lần lượt. Thêm ${x.so} người ${nguoi.vai} nữa thì không việc nào phải đợi người.</p>
    <div class="nhom-nut"><${ChonAI} tt=${tt} nhan="AI cho người mới" ds=${tt.du_an.ai_dung} gia_tri=${ai} dat=${dat_ai} />
      <button class="nut" disabled=${dang} onClick=${them}>${dang ? "Đang thêm…" : "Thêm 1 người"}</button></div>
    ${ai === nguoi.ai && html`<p class="ghi-chu">Người mới dùng chung hạn mức ${tt.ten_ai[ai]} với ${nguoi.ten}, nên hết lượt nhanh hơn.</p>`}</div>`;
}

// Trình duyệt và phần mềm kế hoạch cần: duyệt là app bật và cho cài, bỏ tick món nào thì món đó không được.
function CanDung({ ds, bo, dat_bo }) {
  return html`<div class="loi-kd can-dung" role="group" aria-label="Cần dùng"><b>Cần dùng</b>
    ${ds.map((x, i) => { const web = x.loai === "trinh_duyet", ten = web ? `Trình duyệt cho ${x.ten}` : x.ten, chu = html`<span><b>${ten}</b>${x.de && `: ${x.de}`}
        <span class="ghi-chu"> · ${x.co ? (web ? "Đã bật." : "Máy có sẵn.") : web ? "Đang tắt, duyệt là app bật." : x.lenh_cai ? html`Chưa có, đội sẽ cài: <code>${x.lenh_cai}</code>` : "Chưa có, bạn phải tự cài."}</span></span>`;
      return x.co || !(web || x.lenh_cai) ? html`<p key=${i}>${chu}</p>`
        : html`<label key=${i} class="cong-tac"><input role="switch" type="checkbox" checked=${!bo.includes(i)} onChange=${(e) => dat_bo(e.target.checked ? bo.filter((k) => k !== i) : [...bo, i])} /> ${chu}</label>`; })}</div>`;
}

function TheKeHoach({ t, tt, lenh }) {
  const [ly_do, dat] = useState(""), [theo, dat_theo] = useState([]), [bo, dat_bo] = useState([]);
  const tra = (chon) => lenh("tra_loi_the", { id: t.id, chon, ly_do, theo_phan_bien: theo, bo_can: bo });
  const can = t.can_dung || [], chu = can.length ? t.chi_tiet.split("\n\nCần dùng\n")[0] : t.chi_tiet; // bản chữ có mục này cho AI đọc, ở đây đã có ô tick
  return html`<${Khung} t=${t} tt=${tt} rong=${true} hoi=${t.ngan} ly=${t.phan_bien && t.phan_bien.chu} phai=${html`<pre class="ke-hoach">${chu}</pre>
      ${can.length > 0 && html`<${CanDung} ds=${can} bo=${bo} dat_bo=${dat_bo} />`}
      ${t.viec && html`${t.thieu.map((x) => html`<${ThieuNguoi} key=${x.nguoi} t=${t} x=${x} tt=${tt} lenh=${lenh} />`)}<${SoDoKeHoach} tt=${tt} t=${t} />`}
      ${t.phan_bien && t.phan_bien.ds.length > 0 && html`<${PhanBien} pb=${t.phan_bien} theo=${theo} dat_theo=${dat_theo} />`}`} nut=${html`
    <label class="an-chu" for=${"kh-" + t.id}>Góp ý nếu chưa duyệt</label>
    <input id=${"kh-" + t.id} class="o-chu" placeholder="Góp ý nếu chưa duyệt (không bắt buộc)…" value=${ly_do} onInput=${(e) => dat(e.target.value)} />
    <button class="nut chinh" onClick=${() => tra("cho_phep")}>Duyệt kế hoạch</button>
    <button class="nut nguy" onClick=${() => tra("tu_choi")}>Chưa duyệt</button>`} />`;
}

const MUC_BAO_CAO = [["da_lam", "Đã làm"], ["ai_lam", "Ai làm gì"], ["da_kiem", "Đã kiểm tra"], ["chua_kiem", "Chưa kiểm được"],
  ["vuong_mac", "Vướng mắc và cách xử lý"], ["can_ban", "Bạn cần làm tiếp"]];
const luong = (phut) => !phut ? "dưới 1 phút" : phut < 60 ? `${phut} phút` : `${Math.floor(phut / 60)} giờ ${phut % 60} phút`;
const so_nguoi = (n) => `${n.viec} việc, ${luong(n.phut)}${n.tra_lai ? `, sửa lại ${n.tra_lai} lần` : ""}`;

// Báo cáo cuối (p_thu_ky.py): sản phẩm trước, rồi tới phần chữ của Thư ký; chưa có thì là lời Trưởng nhóm.
export function NoiDungBaoCao({ t, lenh }) {
  const sp = t.san_pham || [], muc = t.muc || {}, dang = t.thu_ky === "dang", nguoi = t.tung_nguoi || [];
  const anh = (t.anh || []).filter((a) => !sp.some((x) => x.tep === a.tep));  // ảnh chứng minh, không phải sản phẩm
  return html`<div class="bao-cao">
    ${dang ? html`<p class="ghi-chu dang-viet" role="status">Thư ký đang viết bản chi tiết, xong sẽ hiện ngay ở đây. Phần chữ dưới đây là lời Trưởng nhóm.</p>`
      : t.thu_ky === "hong" && html`<p class="ghi-chu">Thư ký chưa viết được (${t.ly_do}). Phần chữ dưới đây là lời Trưởng nhóm.</p>`}
    ${sp.length > 0 && html`<h3>Sản phẩm</h3><${SanPham} ds=${sp} />`}
    ${t.tom_tat && html`<h3>Tóm tắt</h3><p>${chu_dep(t.tom_tat)}</p>`}
    ${t.muc ? MUC_BAO_CAO.filter(([k]) => (muc[k] || []).length || k === "chua_kiem" || k === "ai_lam" && nguoi.length).map(([k, ten]) => html`<h3>${ten}</h3>
      ${(muc[k] || []).length > 0 && html`<ul>${muc[k].map((x) => html`<li>${chu_dep(x)}</li>`)}</ul>`}
      ${k === "ai_lam" && nguoi.length > 0 && html`<p class="ghi-chu">${nguoi.map((n) => `${n.ten}: ${so_nguoi(n)}`).join(" · ")}</p>`}
      ${k === "chua_kiem" && !(muc[k] || []).length && html`<p class="ghi-chu">${t.thu_ky === "xong" ? "Không có phần nào được ghi lại." : "Trưởng nhóm không ghi phần nào."}</p>`}`) : chu_dep(t.chu)}
    ${anh.length > 0 && html`<h3>Ảnh kèm báo cáo</h3><${DsAnhThe} anh=${anh} />`}
    ${t.tong && html`<p class="ghi-chu">${t.tong.viec} việc, ${luong(t.tong.phut)} từ lúc duyệt kế hoạch${t.tong.tra_lai ? `, ${t.tong.tra_lai} lần phải sửa lại` : ""}.</p>`}
    ${t.moc !== undefined && t.thu_ky !== "xong" && !dang && html`<button class="nut nho" title="Dùng 1 lượt của AI Trợ lý" onClick=${() => lenh("thu_ky_viet", { moc: t.moc })}>${t.thu_ky ? "Nhờ Thư ký viết lại" : "Nhờ Thư ký viết chi tiết"}</button>`}
  </div>`;
}

function TheBaoCao({ t, tt, lenh }) {
  return html`<${Khung} t=${{ ...t, anh: null }} tt=${tt} dong=${t.thu_ky === "xong" ? "gửi báo cáo, Thư ký viết" : "báo cáo hoàn thành"} hoi=${t.ngan} rong=${true}
    phai=${html`<${NoiDungBaoCao} t=${t} lenh=${lenh} />`} nut=${nut_tra(t, lenh)("ok", "Đã xem", "chinh")} />`;
}

// ---------- đưa vào dự án chính ----------
function TheGop({ t, tt, lenh, mo_hop }) {
  const [tra, dat_tra] = useState(false);
  const [ly_do, dat_ly_do] = useState("");
  const them = t.tep.reduce((s, f) => s + f.them, 0), bot = t.tep.reduce((s, f) => s + f.bot, 0);
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} dong="vừa làm xong" hoi=${`Đưa việc #${t.viec} “${t.tieu_de}” vào dự án chính?`}
    ly=${(t.giao_thang ? "Nhân viên báo: " : "Trưởng nhóm đã rà soát: ") + t.tom_tat}
    phai=${html`<b>${t.tep.length} tệp đã đổi · <span class="them">+${them}</span> <span class="bot">−${bot}</span></b>
      ${(t.canh_bao || []).map((c) => html`<p class="canh-bao">⚠ ${c}</p>`)}
      ${t.ra_soat && html`<p class="ghi-chu">${t.ra_soat === "dang" ? "Người rà độc lập đang rà…" : "Người rà độc lập đã gửi nhận xét cho trưởng nhóm."}</p>`}
      <div class="ds-tep nho">${t.tep.map((f) => html`<div>${f.ten} <span class="them">+${f.them}</span> <span class="bot">−${f.bot}</span></div>`)}</div>
      ${t.cong && html`<pre class="ds-tep nho">${t.cong}</pre>`}
      <p class="ghi-chu">Nhánh <code>${t.nhanh}</code></p>
      <button class="nut nho" onClick=${() => mo_hop({ loai: "diff", ma: t.viec, tieu_de: `Việc #${t.viec}: phần đã đổi` })}>Xem thay đổi</button>`}
    nut=${html`${nut("dua_vao", "Đưa vào dự án chính", "chinh")}
      <button class="nut nguy" aria-expanded=${tra} onClick=${() => dat_tra(!tra)}>Trả lại</button>
      ${!t.ra_soat && html`<button class="nut" title="Một AI khác hãng với người làm đọc phần code đã đổi"
        onClick=${() => lenh("tra_loi_the", { id: t.id, chon: "ra_soat" })}>Nhờ rà độc lập${t.goi_y_ra_soat ? " (nên làm)" : ""}</button>`}
      ${tra && html`<form onSubmit=${(e) => { e.preventDefault(); lenh("tra_loi_the", { id: t.id, chon: "tra_lai", ly_do }); }}>
        <label class="an-chu" for=${"ly-do-" + t.id}>Lý do trả lại</label>
        <input id=${"ly-do-" + t.id} class="o-chu" placeholder="Lý do trả lại (nhân viên và trưởng nhóm sẽ đọc)…" value=${ly_do} onInput=${(e) => dat_ly_do(e.target.value)} />
        <button class="nut nguy" type="submit">Gửi trả lại</button>
      </form>`}`} />`;
}

function TheGit({ t, tt, lenh }) {
  return html`<${Khung} t=${t} tt=${tt} hoi="Dự án này chưa có git, tạo nhé?"
    ly="Mỗi việc làm trong một thư mục riêng (git worktree), nên dự án cần git. App sẽ chạy git init và tạo commit đầu tiên với các tệp đang có. Thư mục .van-phong-ai được git bỏ qua."
    nut=${html`<button class="nut chinh" onClick=${() => lenh("khoi_tao_git")}>Tạo git cho dự án</button>`} />`;
}

function TheLenhKiem({ t, tt, lenh }) {
  const [test, dat_test] = useState(t.test || "");
  const [kiem, dat_kiem] = useState(t.kiem_loi || "");
  return html`<${Khung} t=${t} tt=${tt} hoi="Duyệt lệnh kiểm tra cho cổng tự động?"
    ly="Mỗi việc nhân viên báo xong, app chạy các lệnh này trong thư mục của việc trước khi trưởng nhóm đọc code (không tốn lượt AI), và chạy lại trên dự án chính sau khi gộp. App đã đoán sẵn, bạn sửa nếu cần. Để trống là bỏ qua."
    phai=${html`<label class="nhan" for=${"lk-t-" + t.id}>Lệnh test</label>
      <input id=${"lk-t-" + t.id} class="o-chu mono" value=${test} placeholder="ví dụ: python -B -m unittest" onInput=${(e) => dat_test(e.target.value)} />
      <label class="nhan" for=${"lk-k-" + t.id}>Lệnh kiểm lỗi</label>
      <input id=${"lk-k-" + t.id} class="o-chu mono" value=${kiem} placeholder="ví dụ: npm run lint" onInput=${(e) => dat_kiem(e.target.value)} />`}
    nut=${html`<button class="nut chinh" onClick=${() => lenh("tra_loi_the", { id: t.id, chon: "duyet", test, kiem_loi: kiem })}>Duyệt</button>
      ${nut_tra(t, lenh)("bo_qua", "Bỏ qua, chỉ kiểm phạm vi tệp")}`} />`;
}

// Dự án có sẵn: mời tìm hiểu, đang đọc, rồi bản tóm tắt kèm mục đích để người dùng sửa.
function TheTimHieu({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  if (t.dang) return html`<${Khung} t=${t} tt=${tt} dong="đang đọc dự án" hoi="Đang tìm hiểu dự án…" ly="Có thể mất vài phút, dự án lớn thì lâu hơn. Đọc xong thẻ này hiện bản tóm tắt." />`;
  if (t.tom_tat) return html`<${KetQuaTimHieu} t=${t} tt=${tt} lenh=${lenh} />`;
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.ngan}
    ly="Trưởng nhóm đọc tài liệu, lịch sử và code, rồi tóm tắt: để làm gì, đã xong gì, còn dở gì. Chỉ đọc, không sửa. Tốn một lượt AI."
    phai=${t.loi && html`<p class="canh-bao" role="alert">Chưa tìm hiểu được: ${t.loi}</p>`}
    nut=${html`${nut("tim", t.loi ? "Thử lại" : "Tìm hiểu dự án", "chinh")}${nut("khong", "Không cần")}`} />`;
}

function KetQuaTimHieu({ t, tt, lenh }) {
  const [muc_dich, dat] = useState(t.muc_dich);
  return html`<${Khung} t=${t} tt=${tt} rong=${true} dong="đã đọc xong" hoi=${t.ngan} ly="Sửa mục đích nếu chưa đúng. Bấm Lưu thì cả đội dùng mục đích và bản tóm tắt này."
    phai=${html`${t.loi && html`<p class="canh-bao" role="alert">Lần tìm hiểu lại không xong, đây là bản trước: ${t.loi}</p>`}<label class="nhan" for=${"th-" + t.id}>Mục đích dự án</label>
      <textarea id=${"th-" + t.id} class="o-chu" rows="3" value=${muc_dich} onInput=${(e) => dat(e.target.value)}></textarea>
      <div class="bao-cao">${chu_dep(t.tom_tat)}</div>`}
    nut=${html`<button class="nut chinh" disabled=${!muc_dich.trim()} onClick=${() => lenh("tra_loi_the", { id: t.id, chon: "luu", muc_dich })}>Đúng rồi, lưu</button>
      ${nut_tra(t, lenh)("tim", "Tìm hiểu lại")}${nut_tra(t, lenh)("khong", "Bỏ")}`} />`;
}

const NUT_THE = {
  tam_dung: (t) => t.ly_do === "khoi_dong" ? [["tiep", "Làm tiếp", "chinh"], ["bo", "Bỏ", ""]] : [["tiep", "Cho nhóm làm tiếp", "chinh"]],
  het_luot: (t, tt) => [...t.doi_sang.map((a, i) => ["doi:" + a, `Đổi sang ${tt.ten_ai[a]}`, i ? "" : "chinh"]), ["giu", t.het ? "Đợi rồi tự làm tiếp" : "Giữ nguyên", ""]],
  tinh_tien: () => [["tiep", "Chạy tiếp (có thể bị tính tiền)", "nguy"], ["doi", "Đợi rồi tự làm tiếp", ""]],
  ket: () => [["tiep", "Cho làm tiếp", "chinh"], ["huy", "Hủy việc", "nguy"]],
  thong_bao: () => [["ok", "Đã hiểu", ""]],
};

function TheChung({ t, tt, lenh }) {
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.chu} ly=${[t.loai === "tinh_tien" && "Tài khoản đang dùng lượt mua thêm: chạy tiếp có thể bị tính tiền.",
      (t.loai === "tinh_tien" || t.het) && "Bấm Đợi thì có lượt lại app tự cho làm tiếp, miễn là app đang mở và máy không ngủ."].filter(Boolean).join(" ")}
    nut=${(NUT_THE[t.loai] || NUT_THE.thong_bao)(t, tt).map((n) => nut_tra(t, lenh)(...n))} />`;
}

function TheXemAnh({ t, tt, lenh }) {
  return html`<${Khung} t=${t} tt=${tt} dong="gửi ảnh cho bạn" hoi=${t.ngan} ly="Bấm vào ảnh để xem lớn. Muốn sửa gì thì nhắn trong khung chat."
    nut=${nut_tra(t, lenh)("ok", "Đã xem", "chinh")} />`;
}

function ThePhanVai({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} rong=${true} hoi=${`${ten_nguoi(tt, t.nguoi)} đề xuất phân vai, áp dụng nhé?`} ly=${t.ly_do}
    phai=${html`<div style="overflow-x: auto"><table class="bang"><thead><tr><th>Tên</th><th>Vai</th><th>Nhiệm vụ</th><th>AI và lý do</th></tr></thead>
      <tbody>${t.doi.map((p) => html`<tr><td>${p.ten}${p.giu ? html` <span class="nhan-nho xam">giữ nguyên</span>` : p.ma ? "" : html` <span class="nhan-nho xanh">mới</span>`}</td><td><span class="o-vai"><${AnhVai} ...${p} />${p.vai}</span></td><td>${p.nhiem_vu}</td><td>${tt.ten_ai[p.ai] || p.ai || "Claude"}${p.ten_mo_hinh && " · " + p.ten_mo_hinh}${p.ly_do && html`<div class="ghi-chu">${p.ly_do}.</div>`}</td></tr>`)}</tbody></table></div>
      <p class="ghi-chu">Người bạn tự sắp sẽ được giữ nguyên.</p>`}
    nut=${html`${nut("ap_dung", "Áp dụng (khuyên dùng)", "chinh")}${nut("giu", "Giữ đội hiện tại")}`} />`;
}

// Đội gợi ý theo ngành: sửa từng ô, bỏ bớt người, rồi bấm Lập đội.
function TheLapDoi({ t, tt, lenh }) {
  const [doi, dat] = useState(t.doi);
  if (t.dang && t.nho_san) return html`<${Khung} t=${t} tt=${tt} hoi="Đang chọn AI hợp với từng vai…" ly="Mất vài giây, không tốn lượt." />`;
  if (t.dang) return html`<${Khung} t=${t} tt=${tt} hoi="Trưởng nhóm đang tìm chức danh hợp với ngành này…"
    ly="Chỉ tra một lần. Tìm xong app nhớ lại, dự án sau cùng ngành không tốn lượt nữa." />`;
  const o = (i, k, v) => dat(doi.map((p, j) => (j === i ? { ...p, [k]: v, ...(k === "ai" ? { mo_hinh: "", ly_do: "", ...(v === p.ai_du_phong && { ai_du_phong: "" }) } : {}), ...((k === "ai" || k === "mo_hinh") && { muc_nghi: "" }) } : p)));
  const ds_mh = (p) => (t.mo_hinh || {})[p.ai] || [];  // thẻ lưu từ bản cũ không có danh sách model
  const chon = (p, i, k, nhan, ds) => html`<select class="o-chu" aria-label=${`${nhan} của ${p.ten}`} value=${p[k] || ""} onChange=${(e) => o(i, k, e.target.value)}>
    <option value="" selected=${!p[k]}>Mặc định</option>${ds.map((m) => html`<option key=${m.ma} value=${m.ma} selected=${m.ma === p[k]}>${m.ten}</option>`)}</select>`;
  const nhap = (p, i, k, nhan) => html`<input class="o-chu" aria-label=${`${nhan} của người ${i + 1}`} value=${p[k]} onInput=${(e) => o(i, k, e.target.value)} />`;
  return html`<${Khung} t=${t} tt=${tt} rong=${true} hoi=${`Lập đội này cho dự án${t.ten_nganh ? ` ${t.ten_nganh}` : ""}?`}
    ly="App gợi ý AI theo vai, bạn sửa tùy ý. Bỏ chọn người không cần. Bấm “Lập đội” thì trưởng nhóm bắt đầu: đọc tài liệu (nếu có), hỏi lại bạn rồi trình kế hoạch."
    phai=${html`<div style="overflow-x: auto"><table class="bang lap-doi"><thead><tr><th>Chọn</th><th>Tên</th><th>Chức danh</th><th>Nhiệm vụ</th></tr></thead>
      ${doi.map((p, i) => html`<tbody key=${i} class=${p.chon ? "" : "bo-chon"}><tr>
        <td><input role="switch" type="checkbox" aria-label=${`Chọn ${p.ten}`} checked=${p.chon} onChange=${(e) => o(i, "chon", e.target.checked)} /></td>
        <td>${nhap(p, i, "ten", "Tên")}</td><td><span class="o-vai"><${AnhVai} ...${p} />${nhap(p, i, "vai", "Chức danh")}</span></td><td>${nhap(p, i, "nhiem_vu", "Nhiệm vụ")}</td>
      </tr><tr class="hang-ai"><td></td><td colspan="3"><div>
        <label class="nhan">AI<${ChonAI} tt=${tt} nhan=${`AI của ${p.ten}`} ds=${tt.du_an.ai_dung} gia_tri=${p.ai} dat=${(v) => o(i, "ai", v)} /></label>
        <label class="nhan">Model${chon(p, i, "mo_hinh", "Model", ds_mh(p))}</label>
        <label class="nhan">Mức suy nghĩ${chon(p, i, "muc_nghi", "Mức suy nghĩ", (ds_mh(p).find((m) => m.ma === p.mo_hinh) || { muc: [] }).muc)}</label>
        <label class="nhan">Dự phòng<${ChonAI} tt=${tt} nhan=${`AI dự phòng của ${p.ten}`} ds=${tt.du_an.ai_dung.filter((a) => a !== p.ai)} trong="Không có" gia_tri=${p.ai_du_phong} dat=${(v) => o(i, "ai_du_phong", v)} /></label>
        </div>${p.ly_do && html`<p class="ghi-chu">${p.ly_do}.</p>`}</td>
      </tr></tbody>`)}</table></div>`}
    nut=${html`<button class="nut chinh" disabled=${!doi.some((p) => p.chon)} onClick=${() => lenh("tra_loi_the", { id: t.id, chon: "lap", doi })}>Lập đội (${doi.filter((p) => p.chon).length} người)</button>
      <button class="nut" onClick=${() => dat([...doi, { ten: "Người mới", vai: "", nhiem_vu: "", ai: tt.du_an.ai_dung[0], ai_du_phong: "", chon: true }])}>Thêm người</button>
      ${nut_tra(t, lenh)("bo", "Để sau")}`} />`;
}

function TheKyNang({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} hoi=${`Lưu kỹ năng mới “${t.ten}” vào kho?`} ly=${t.mo_ta}
    phai=${html`<details><summary>Xem nội dung</summary><pre class="ds-tep nho">${t.noi_dung}</pre></details>`}
    nut=${html`${nut("luu", "Lưu vào kho", "chinh")}${nut("bo", "Bỏ")}`} />`;
}

function TheNangCap({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} rong=${true} hoi=${`Tự nâng cấp: đạt ${t.diem_moi}/${t.so_bai} bài thử (bản cũ ${t.diem_cu}/${t.so_bai}), áp dụng nhé?`}
    ly=${`${t.ly_do} · Token: ${t.token_moi.toLocaleString("vi-VN")} (cũ ${t.token_cu.toLocaleString("vi-VN")})`}
    phai=${html`<details><summary>Xem lời dặn mới và từng bài</summary><div class="hai-cot">
      <div><b>Lời dặn thêm mới cho trưởng nhóm</b><pre class="ds-tep">${t.de_xuat.truong_nhom || "(trống)"}</pre></div>
      <div><b>Lời dặn thêm mới cho nhân viên</b><pre class="ds-tep">${t.de_xuat.nhan_vien || "(trống)"}</pre></div></div>
      <ul class="ghi-chu">${t.chi_tiet.map((x) => html`<li>${x.bai} (${x.cau_hinh === "moi" ? "mới" : "cũ"}): ${x.dat ? "✅" : "❌"} ${x.ly_do}</li>`)}</ul></details>`}
    nut=${html`${nut("ap_dung", "Áp dụng", "chinh")}${nut("bo", "Bỏ")}`} />`;
}

function TheCauHoi({ t, tt, lenh }) {
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.cau_hoi.length === 1 ? t.cau_hoi[0].hoi : `${ten_nguoi(tt, t.nguoi)} cần bạn trả lời ${t.cau_hoi.length} câu`}
    ly=${t.cau_hoi.length === 1 ? "" : t.tieu_de} phai=${html`<div class=${t.cau_hoi.length === 1 ? "mot-cau" : ""}><${TheHoi} t=${t} lenh=${lenh} /></div>`} />`;
}

// ---------- phòng Kiểm định ----------
function TheKiemDinh({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.ngan} ly=${t.chi_tiet} nut=${html`${nut("kiem_dinh", "Kiểm định", "chinh")}${nut("khong", "Không cần")}`} />`;
}

function TheKdChoBan({ t, tt, lenh }) {
  return html`<${Khung} t=${t} tt=${tt} rong=${true} hoi=${t.ngan}
    ly="Hai bên đã bàn mà chưa thống nhất. Chọn Sửa thì trưởng nhóm sẽ giao người sửa; Bỏ qua thì giữ nguyên."
    phai=${t.loi.map((x) => html`<div key=${x.ma} class="loi-kd">
      <b>K${x.ma} · ${x.muc} · ${x.vi_tri}</b><p>${x.mo_ta}</p>${x.cach_sua && html`<p class="ghi-chu">Cách sửa đề xuất: ${x.cach_sua}</p>`}
      <ul class="ghi-chu">${x.trao_doi.map((r, i) => html`<li key=${i}><b>${r.ben}:</b> ${r.noi_dung}</li>`)}</ul>
      <div class="nhom-nut"><button class="nut chinh nho" onClick=${() => lenh("tra_loi_the", { id: t.id, loi: x.ma, chon: "sua" })}>Sửa</button>
        <button class="nut nho" onClick=${() => lenh("tra_loi_the", { id: t.id, loi: x.ma, chon: "bo_qua" })}>Bỏ qua</button></div></div>`)} />`;
}

function TheKdKiemLai({ t, tt, lenh }) {
  const nut = nut_tra(t, lenh);
  return html`<${Khung} t=${t} tt=${tt} hoi=${t.ngan}
    ly=${t.da_sua.length > 0 && "Kiểm lại: AI đã tìm ra mỗi lỗi xem lỗi đó đã sửa đúng chưa (mỗi AI một lượt). Lỗi sửa chưa đạt sẽ được bàn lại với trưởng nhóm."}
    phai=${html`${t.da_sua.length > 0 && html`<b>Đã sửa</b><ul>${t.da_sua.map((x) => html`<li key=${x.ma}>K${x.ma}: ${x.mo_ta} (việc #${x.viec})</li>`)}</ul>`}
      ${t.chua_giao.length > 0 && html`<b>Trưởng nhóm chưa giao sửa (đã nhắc một lần)</b>
        <ul>${t.chua_giao.map((x) => html`<li key=${x.ma}>K${x.ma} · ${x.muc}: ${x.mo_ta}</li>`)}</ul>`}`}
    nut=${html`${t.da_sua.length > 0 && nut("kiem_lai", "Kiểm lại", "chinh")}${t.chua_giao.length > 0 && nut("nhac", "Nhắc trưởng nhóm giao")}${nut("khong", "Kết thúc kiểm định")}`} />`;
}

export function TheHoi({ t, lenh }) {
  const n = t.cau_hoi.length;
  const [buoc, dat_buoc] = useState(0);
  const [rieng] = useState(() => Math.random());  // một câu hỏi có thể hiện ở hai chỗ, trùng tên nhóm thì hai bản giành nút chọn của nhau
  // Lựa chọn nên dùng được chọn sẵn; người dùng đổi được.
  const [tra_loi, dat_tra_loi] = useState(() => t.cau_hoi.map((c) => ({
    chon: c.lua_chon.map((l, i) => (l.khuyen_dung ? i : -1)).filter((i) => i >= 0).slice(0, c.nhieu ? 99 : 1), khac: "" })));
  const cau = t.cau_hoi[buoc], tl = tra_loi[buoc];
  const doi = (i) => dat_tra_loi(tra_loi.map((x, k) => k !== buoc ? x : {
    ...x, chon: cau.nhieu ? (x.chon.includes(i) ? x.chon.filter((j) => j !== i) : [...x.chon, i]) : [i] }));
  const dat_khac = (v) => dat_tra_loi(tra_loi.map((x, k) => (k === buoc ? { ...x, khac: v } : x)));
  const tiep = (bo_qua) => {
    const moi = bo_qua ? tra_loi.map((x, k) => (k === buoc ? { chon: [], khac: "" } : x)) : tra_loi;
    if (bo_qua) dat_tra_loi(moi);
    if (buoc < n - 1) dat_buoc(buoc + 1);
    else lenh("tra_loi_the", { id: t.id, tra_loi: moi });
  };
  const ten_nhom = rieng + `hoi-${t.id}-${buoc}`;
  return html`<div class="the-hoi" role="group" aria-label=${t.tieu_de || "Câu hỏi"}>
    <div class="buoc">Câu ${buoc + 1}/${n}${t.tieu_de ? " · " + t.tieu_de : ""}</div>
    <div class="cau" id=${ten_nhom}>${cau.hoi}${cau.nhieu ? html` <span class="buoc">(chọn được nhiều)</span>` : ""}</div>
    ${sap_lua_chon(cau.lua_chon).map((l) => html`<label key=${l.i} class=${"lua-chon" + (tl.chon.includes(l.i) ? " chon" : "")}>
      <input type=${cau.nhieu ? "checkbox" : "radio"} name=${ten_nhom} checked=${tl.chon.includes(l.i)} onChange=${() => doi(l.i)} />
      <span><b>${l.nhan}</b>${l.khuyen_dung ? " (khuyên dùng)" : ""}${l.mo_ta && html`<span class="mo-ta">${l.mo_ta}</span>`}</span>
    </label>`)}
    <label class="an-chu" for=${ten_nhom + "-khac"}>Khác</label>
    <input id=${ten_nhom + "-khac"} class="o-chu" placeholder="Khác: tự gõ…" value=${tl.khac} onInput=${(e) => dat_khac(e.target.value)} />
    <div class="nhom-nut" style="justify-content: space-between">
      <span class="nhom-nut">
        ${buoc > 0 && html`<button class="nut trong nho" onClick=${() => dat_buoc(buoc - 1)}>‹ Câu trước</button>`}
        <button class="nut trong nho" onClick=${() => tiep(true)}>Bỏ qua câu này</button>
      </span>
      <button class="nut chinh nho" onClick=${() => tiep(false)}>${buoc < n - 1 ? "Câu tiếp ›" : "Gửi trả lời"}</button>
    </div>
  </div>`;
}

// Mọi loại thẻ, gấp nhất đứng đầu: [chữ ngắn trên tab, thẻ]. Thêm loại thẻ mới ở Python thì thêm một dòng ở đây.
const THE = {
  quyen: ["Xin quyền", TheQuyen], treo: ["AI im lặng", TheTreo], duyet_ke_hoach: ["Duyệt kế hoạch", TheKeHoach],
  tinh_tien: ["Có thể bị tính tiền", TheChung], het_luot: ["Hết lượt", TheChung], tam_dung: ["Nhóm tạm dừng", TheChung], ket: ["Việc bị kẹt", TheChung],
  git: ["Tạo git", TheGit], tim_hieu: ["Tìm hiểu dự án", TheTimHieu], hoi: ["Câu hỏi", TheCauHoi], gop: ["Gộp việc", TheGop], lenh_kiem: ["Lệnh kiểm tra", TheLenhKiem],
  lap_doi: ["Gợi ý đội", TheLapDoi], phan_vai: ["Phân vai", ThePhanVai], kd_cho_ban: ["Lỗi chưa thống nhất", TheKdChoBan],
  kd_kiem_lai: ["Kiểm lại lỗi", TheKdKiemLai], kiem_dinh: ["Kiểm định", TheKiemDinh], nang_cap: ["Tự nâng cấp", TheNangCap],
  xem_anh: ["Xem ảnh", TheXemAnh], bao_cao: ["Báo cáo", TheBaoCao], ky_nang: ["Kỹ năng mới", TheKyNang], thong_bao: ["Thông báo", TheChung],
};
const THU_TU = Object.keys(THE);
const cua_the = (t) => THE[t.loai] || THE.thong_bao;
export const ten_the = (t) => cua_the(t)[0] + (t.viec ? ` #${t.viec}` : "");
const GAP = ["quyen", "duyet_ke_hoach", "treo"];
const the_gap = (tt) => tt.the.findLast((t) => GAP.includes(t.loai));  // thẻ gấp mới nhất: AI đang đứng chờ

// Gọi lam() khi có thẻ chưa từng bung. Đã bấm Thu gọn thì giữ đóng tới khi có thẻ khác. bo_cu: thẻ có sẵn lúc mở trang thì không tính.
export function khi_co_the_moi(tt, bat, lam, bo_cu = false) {
  const ma = tt.the.map((x) => tt.du_an.duong_dan + x.id), da = useRef(null);
  da.current ??= new Set(bo_cu ? ma : []);
  useEffect(() => {
    const moi = bat ? ma.filter((x) => !da.current.has(x)) : [];
    moi.forEach((x) => da.current.add(x));
    if (moi.length) lam();
  }, [ma.join(), bat]);
}

// Khi không nhìn thấy khối lớn (đang ở trang khác, hoặc chat che kín trên điện thoại): thẻ mới thì khối bung ra giữa màn, thu gọn thì còn một nút.
export function KhuQuyen({ tt, lenh, mo_hop }) {
  const [mo, dat_mo] = useState(false), dang = useRef(null);
  khi_co_the_moi(tt, true, () => dat_mo(true), true);
  if (!tt.the.length) return null;
  return html`<div class=${"khu-quyen" + (mo ? " mo" : "")} aria-live="polite">
    <button class="nut nho chinh" aria-expanded=${mo} onClick=${() => dat_mo(!mo)}>${mo ? "Thu gọn thẻ" : `${tt.the.length} thẻ chờ bạn quyết`}</button>
    ${mo && html`<${KhoiQuyet} tt=${tt} lenh=${lenh} mo_hop=${mo_hop} dang=${dang} />`}</div>`;
}

// Khối màu lớn ở trang Văn phòng: một việc đang quyết, các việc chờ khác là tab ở đáy khối.
// dang: ref giữ id thẻ đang xem, trang Văn phòng cũng đổi được (bấm ô vàng trên dòng thời gian)
export function KhoiQuyet({ tt, lenh, mo_hop, dang }) {
  const ds = [...tt.the].sort((a, b) => THU_TU.indexOf(a.loai) - THU_TU.indexOf(b.loai));
  const [, ve_lai] = useState(0);
  // Thẻ đang xem thì giữ nguyên tới khi xong, thẻ mới tới chỉ thêm tab: không đổi nút ngay dưới tay người dùng.
  const luc_doi = useRef(0), o = useRef(null), gap = the_gap(tt);
  useEffect(() => {  // thẻ gấp mới tới thì lên trước, trừ khi người dùng đang trỏ chuột hay gõ trong khối
    const dang_xem = ds.find((t) => t.id === dang.current);
    if (!gap || !dang_xem || GAP.includes(dang_xem.loai) || o.current.matches(":hover, :focus-within")) return;
    dang.current = gap.id; luc_doi.current = Date.now(); ve_lai((n) => n + 1);
  }, [gap && gap.id]);
  if (!ds.some((t) => t.id === dang.current)) {
    if (dang.current !== null) luc_doi.current = Date.now();
    dang.current = ds.length ? ds[0].id : null;
  }
  // Bấm đúp vào nút của thẻ vừa xong thì cú bấm thứ hai không được rơi vào thẻ kế tiếp.
  const chan = (e) => { if (Date.now() - luc_doi.current < 500) { e.preventDefault(); e.stopPropagation(); } };
  const lam = tt.doi.filter((t) => t.dang_chay).length;
  if (!ds.length) return html`<div class="khoi-quyet trong" role="status">${tt.du_an.tam_dung ? `${tt.du_an.tam_dung}. Nhắn cho nhóm để làm tiếp.`
    : `Không có gì cần bạn quyết. ${lam ? `${lam} người đang làm.` : "Nhắn Trưởng nhóm khi có việc."}`}</div>`;
  return html`<section class="khoi-quyet" ref=${o} aria-label="Việc cần bạn quyết" onClickCapture=${chan}>
    ${ds.map((t) => { const [, The] = cua_the(t);  // thẻ khác vẫn giữ (ẩn đi) để không mất chữ đang gõ
      return html`<div key=${t.id} hidden=${t.id !== dang.current}><${The} t=${t} tt=${tt} lenh=${lenh} mo_hop=${mo_hop} /></div>`; })}
    ${ds.length > 1 && html`<div class="sau" role="group" aria-label="Các việc đang chờ bạn">
      ${ds.map((t) => html`<button key=${t.id} aria-pressed=${t.id === dang.current} onClick=${() => { dang.current = t.id; ve_lai((n) => n + 1); }}>
        <b>${ten_the(t)}</b><span>${t.nguoi && tt.doi.some((x) => x.id === t.nguoi) ? ten_nguoi(tt, t.nguoi) : "HM Ai Office"}</span></button>`)}</div>`}
  </section>`;
}
