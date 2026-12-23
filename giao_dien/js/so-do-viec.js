// Sơ đồ việc (bố cục "Sơ đồ việc") và cột Kế hoạch (bố cục "Trò chuyện"): nhìn theo việc, không theo người.
import { html, useEffect, useRef, useState } from "../thu-vien/preact-htm.module.js";
import { AnhVai } from "./chibi.js";
import { ten_the } from "./the.js";
import { BT, dai, dang_lam, TEN_TT_VIEC, ten_nguoi } from "./tien-ich.js";

const dong = (v) => ["xong", "huy"].includes(v.trang_thai);
const ngay = (giay) => new Date(giay * 1000).toLocaleDateString("vi-VN", { day: "numeric", month: "numeric" });
const mo_viec = (mo_hop, v) => mo_hop({ loai: "nhat_ky_viec", ma: v.ma, tieu_de: `Việc #${v.ma} ${v.tieu_de}` });

// Việc của kế hoạch đang làm: đúng những việc thanh tiến độ đang đếm (p_viec.xem_tien_do lấy các mã mới nhất).
export function viec_ke_hoach(tt) {
  const so = tt.tien_do.xong + tt.tien_do.mo;
  return so ? tt.viec.filter((v) => v.trang_thai !== "huy").sort((a, b) => a.ma - b.ma).slice(-so) : [];
}

// Thẻ đang đợi người dùng của một việc. Thẻ xin quyền, câu hỏi không ghi mã việc: tính cho việc người đó đang làm.
const the_cua = (tt, v) => tt.the.find((x) => x.viec ? x.viec === v.ma
  : x.nguoi && x.nguoi === v.nguoi && ["dang_lam", "dang_sua_lai", "bi_chan"].includes(v.trang_thai));

// kieu: xong | doi (đợi người dùng) | ket | lam | cho
export function tinh_viec(tt, v) {
  const the = the_cua(tt, v), t = tt.doi.find((x) => x.id === v.nguoi);
  if (dong(v)) return { kieu: "xong", chu: TEN_TT_VIEC[v.trang_thai] };
  if (the) return { kieu: "doi", chu: ten_the(the), the };
  if (v.ket) return { kieu: "ket", chu: "Bị kẹt" };
  if (v.trang_thai === "cho_lam") return { kieu: "cho", chu: v.chua_mo || "chưa tới" };
  const dl = t && t.dang_chay && v.trang_thai !== "cho_duyet" && dang_lam(tt, t);
  return { kieu: "lam", chu: dl ? dl.chu + (dl.da && `, đã ${dl.da}`) : TEN_TT_VIEC[v.trang_thai], da: dl ? dl.da : "" };
}

// Bước của một việc: 0 làm, 1 cổng kiểm tra đang chạy, 2 trưởng nhóm rà soát, 3 đợi đưa vào dự án chính. Việc chạy thử và việc chưa mở thì không có bước.
export const BUOC = ["làm", "kiểm tra", "rà soát", "đưa vào dự án"];
export function buoc_viec(tt, v) {
  if (v.thu || v.trang_thai === "cho_lam" || dong(v)) return -1;
  if (tt.the.some((x) => x.loai === "gop" && x.viec === v.ma)) return 3;
  return v.trang_thai !== "cho_duyet" ? 0 : v.cong_dat == null ? 1 : 2;
}

// Các giai đoạn của kế hoạch đang làm: { so, ten, viec, xong, kieu: xong | lam | cho, giay }. so = 0: việc sửa nhanh và giao thẳng, nằm ngoài các bước.
export function cac_giai_doan(tt) {
  const ke = viec_ke_hoach(tt);
  return chia_giai_doan([...ke, ...tt.viec.filter((v) => !dong(v) && !ke.includes(v))], tt.tien_do.ten_gd, (v) => !ke.includes(v));
}

// Cả dự án: mỗi kế hoạch đã duyệt một hàng, cũ ở trên. Việc có từ trước kế hoạch đầu tiên thì gom vào một hàng riêng.
export function cac_ke_hoach(tt) {
  const nhom = tt.ke_hoach.map((k) => ({ ...k, viec: [] })), dau = { moc: -1, ten: "Việc ngoài kế hoạch", ten_gd: [], viec: [] }, cuoi = nhom.at(-1);
  for (const v of tt.viec) if (v.trang_thai !== "huy") (nhom.findLast((k) => k.moc < v.ma) || dau).viec.push(v);
  return [dau, ...nhom].filter((k) => k.viec.length || (k === cuoi && tt.tien_do.ten_gd.length)).map((k) => {
    const co = Math.max(0, ...k.viec.map((v) => v.giai_doan)), dang = k === cuoi && tt.tien_do.ten_gd.length;
    return { ...k, ten: k.ten || k.viec[0]?.tieu_de || "Kế hoạch không có tên", xong: k.viec.length > 0 && k.viec.every(dong) && !(dang && tt.tien_do.chua_giao), gd: chia_giai_doan(k.viec, dang ? tt.tien_do.ten_gd : k.ten_gd.slice(0, co)) };
  });
}

function chia_giai_doan(ke, ten, la_ngoai = () => false) {
  const ngoai = ke.filter((v) => v.giao_thang || !v.giai_doan || la_ngoai(v)), trong = ke.filter((v) => !ngoai.includes(v));
  const cuoi = Math.max(0, ...trong.map((v) => v.giai_doan)), kq = [];
  for (let so = 1; so <= Math.max(ten.length, cuoi); so++) {
    const viec = trong.filter((v) => v.giai_doan === so);
    if (viec.length || so > cuoi) kq.push({ so, ten: ten[so - 1] || "Giai đoạn " + so, viec });  // số bị bỏ qua thì không vẽ
  }
  if (ngoai.length) kq.push({ so: 0, ten: ngoai.every((v) => v.giao_thang) ? "Việc giao thẳng" : "Sửa thêm", viec: ngoai });
  let mo = true;  // mọi giai đoạn trước đã xong
  for (const g of kq) {
    g.xong = g.viec.filter((v) => v.trang_thai === "xong").length;
    g.giay = g.viec.reduce((a, v) => a + v.giay_lam, 0);
    const het = g.viec.length > 0 && g.xong === g.viec.length;
    g.kieu = het ? "xong" : g.viec.length && (mo || !g.so || g.viec.some((v) => v.trang_thai !== "cho_lam")) ? "lam" : "cho";
    if (g.so) mo = mo && het;
  }
  return kq;
}
export const phu_giai_doan = (g) => !g.viec.length ? "Chưa chia việc" : [`${g.xong}/${g.viec.length} việc`, g.giay >= 60 && `đã làm ${dai(g.giay)}`].filter(Boolean).join(", ");

// AI đang chạy đúng việc này: tia cầu vồng chạy theo viền ô từ trái sang phải rồi theo dây sang việc sau
const dang_sang = (tt, v) => tinh_viec(tt, v).kieu === "lam" && ["dang_lam", "dang_sua_lai"].includes(v.trang_thai)
  && tt.doi.some((x) => x.id === v.nguoi && x.dang_chay);

// Một tia gồm 12 khúc màu nối đuôi, từ cam ở đầu qua đỏ, tím tới xanh dương; dai là độ dài đường, để tia dài như nhau trên mọi đường.
const tia = (d, dai, o_day = "") => Array.from({ length: 12 }, (_, k) => html`<path key=${d + k} class=${"tia " + o_day} pathLength=${dai} style=${`stroke: hsl(${398 - k * 16} 92% 60%); --k: ${k}; --dai: ${dai}px`} d=${d} />`);
// hai nửa viền của ô 84×84: từ giữa cạnh trái vòng lên trên và vòng xuống dưới, gặp nhau giữa cạnh phải
const VIEN = ["M1 42V21A20 20 0 0 1 21 1H63A20 20 0 0 1 83 21V42", "M1 42V63A20 20 0 0 0 21 83H63A20 20 0 0 0 83 63V42"];

// BUOC_X, HANG: khoảng cách hai cột, hai hàng; LE: từ mép khung tới giữa ô đầu; TREN: đầu khung; KHE: chỗ của chốt giữa hai giai đoạn
const BUOC_X = 144, HANG = 206, LE = 98, TREN = 92, KHE = 48, O = 42, MAX_HANG = 4;
// giữa hai kế hoạch: TEN_KH là dòng tên phía trên khung, CACH_KH là khoảng trống; O_BC: từ khung cuối tới giữa ô báo cáo
const TEN_KH = 48, CACH_KH = 44, O_BC = 104;

// Xếp việc trong một giai đoạn: cột theo thứ tự phải đợi, mỗi cột tối đa MAX_HANG ô. Việc chạy thử đợi mọi việc khác.
function xep_giai_doan(g) {
  const ds = g.kieu === "xong" ? g.viec.slice(-6) : [...g.viec.filter((v) => dong(v)).slice(-6), ...g.viec.filter((v) => !dong(v))];
  const theo_ma = new Map(ds.map((v) => [v.ma, v]));
  const doi = (v) => (v.bi_chan_boi || []).filter((m) => m !== v.ma && theo_ma.has(m));
  const truoc = (v) => {
    if (!v.thu) return doi(v);
    const khac = ds.filter((x) => (x.thu || 0) < v.thu);
    return khac.filter((x) => !khac.some((y) => doi(y).includes(x.ma) || (y.thu > (x.thu || 0)))).map((x) => x.ma);
  };
  const sau_bac = new Map();
  const bac = (v, qua = []) => {
    if (sau_bac.has(v.ma)) return sau_bac.get(v.ma);
    if (qua.includes(v.ma)) return 0;  // hai việc chờ vòng nhau
    const b = Math.max(0, ...truoc(v).map((m) => bac(theo_ma.get(m), [...qua, v.ma]) + 1));
    sau_bac.set(v.ma, b);
    return b;
  };
  ds.forEach((v) => bac(v));
  // việc phải đợi nào đã nối gián tiếp qua việc khác thì thôi vẽ dây
  const toi = (a, b, qua = new Set()) => truoc(theo_ma.get(b)).some((m) => m === a || (!qua.has(m) && toi(a, m, qua.add(m))));
  const noi = new Map(ds.map((v) => [v.ma, truoc(v).filter((m) => !truoc(v).some((x) => x !== m && toi(m, x) && !toi(x, m)))]));
  const dem = ds.reduce((a, v) => a.set(sau_bac.get(v.ma), (a.get(sau_bac.get(v.ma)) || 0) + 1), new Map());
  const cao = Math.min(MAX_HANG, Math.max(1, ...dem.values()));
  const hang = new Map(), cot = [];
  for (let b = 0; b <= Math.max(-1, ...sau_bac.values()); b++) {
    const tb = (v) => { const h = truoc(v).map((m) => hang.get(m)).filter((x) => x != null); return h.length ? h.reduce((x, y) => x + y) / h.length : 0; };
    const lop = ds.filter((v) => sau_bac.get(v.ma) === b).sort((x, y) => tb(x) - tb(y) || x.ma - y.ma);  // gần việc phải đợi để dây ít cắt nhau
    for (let i = 0; i < lop.length; i += MAX_HANG) {
      const c = lop.slice(i, i + MAX_HANG);
      const du = (cao - c.length) / 2, lech = Math.max(-du, Math.min(du, c.reduce((a, v) => a + tb(v), 0) / c.length));  // cột ngắn thì đứng ngang việc phải đợi
      c.forEach((v, h) => hang.set(v.ma, h - (c.length - 1) / 2 + lech));
      cot.push(c);
    }
  }
  return { ds, cot, noi, hang, theo_ma, an: g.viec.length - ds.length, rong: 2 * LE + Math.max(0, cot.length - 1) * BUOC_X };
}

// dây cong nối hai điểm, đi ra và đi vào theo chiều ngang
const duong = (x1, y1, x2, y2) => { const c = Math.max(16, (x2 - x1) / 2); return `M${x1} ${y1}C${x1 + c} ${y1} ${x2 - c} ${y2} ${x2} ${y2}`; };

export function SoDoViec({ tt, mo_the, mo_hop, chon_trang }) {
  const khung = useRef(null), [co, dat_co] = useState({ w: 0, h: 0 }), [phong, dat_phong] = useState(null);  // phong null: vừa màn hình nhưng không nhỏ quá mức đọc được; 0: vừa hẳn
  useEffect(() => {
    const xem = new ResizeObserver(() => dat_co({ w: khung.current.clientWidth, h: khung.current.clientHeight }));
    xem.observe(khung.current);
    return () => xem.disconnect();
  }, []);
  // mọi tia chung một nhịp, để tia trên dây nối tiếp đúng lúc tia trên viền tới cạnh phải
  useEffect(() => khung.current.getAnimations({ subtree: true }).forEach((a) => { if (/^tia-/.test(a.animationName)) a.startTime = 0; }));

  const ke = cac_ke_hoach(tt).map((k) => ({ ...k, gd: k.gd.map((g) => ({ ...g, ...xep_giai_doan(g) })) }));
  for (const k of ke) {
    const nhieu = Math.max(1, ...k.gd.flatMap((g) => g.cot.map((c) => c.length)));
    k.cao = TREN + nhieu * HANG + 8;
    k.giua = TREN + nhieu * HANG / 2 - 52;
    k.rong = 0;
    for (const g of k.gd) {
      if (!g.so && k.bc) k.rong += O_BC + 62;  // việc sửa thêm đứng sau ô báo cáo
      g.x = k.rong; k.rong += g.rong + KHE;
      if (g.so) k.bc = k.rong - KHE + O_BC;
    }
    k.rong = Math.max(k.rong - KHE, k.bc ? k.bc + 62 : 0);
  }
  const nay = ke.at(-1), vua_o = (r, c) => Math.max(.2, Math.min(1, (co.w - 48) / r, (co.h - 76) / c)), vua = nay ? vua_o(nay.rong, nay.cao + TEN_KH) : 1;
  // chỗ đứng của từng kế hoạch khi chia thành so_cot cột; thường là một cột, "Cả dự án" thì lấy số cột cho chữ to nhất
  const xep_cot = (so_cot) => {
    const tong = ke.reduce((a, k) => a + k.cao + TEN_KH + CACH_KH, 0), cho = [];
    let x = 0, y = 0, rong = 0, cao = 0, cot = 0, da = 0;
    for (const k of ke) {
      const h = k.cao + TEN_KH + CACH_KH;
      if (y && da + h / 2 > tong / so_cot * (cot + 1)) { cot++; x = rong + CACH_KH * 2; y = 0; }
      cho.push([x, y + TEN_KH]);
      y += h; da += h;
      rong = Math.max(rong, x + k.rong);
      cao = Math.max(cao, y - CACH_KH);
    }
    return { cho, rong, cao, z: vua_o(rong, cao) };
  };
  const { cho, rong, cao, z: z_ca } = phong === "ca" ? [1, 2, 3, 4, 5].map(xep_cot).reduce((a, b) => b.z > a.z ? b : a) : xep_cot(1);
  ke.forEach((k, i) => {
    [k.x, k.y] = cho[i];
    k.giua += k.y;
    if (k.bc) k.bc += k.x;
    for (const g of k.gd) g.x += k.x;
  });
  const z = phong > 0 ? phong : phong === "ca" ? z_ca : phong === 0 ? vua : Math.max(.85, vua);
  const toi_cho = () => { const tim = (x) => [...khung.current.querySelectorAll(x)];
    (tim(".sd-nut:is(.doi, .ket, .lam)")[0] || tim(".sd-khung:is(.lam, .cho)")[0] || tim(".sd-nut").at(-1))?.scrollIntoView({ block: "center", inline: "center" }); };
  const co_viec = ke.length > 0, dang_o = ke.map((k) => k.gd.findIndex((g) => g.kieu === "lam")).join();
  useEffect(() => { if (co.w) toi_cho(); }, [co.w > 0, co_viec, dang_o, phong]);  // sơ đồ dài hơn màn hình thì đứng ở chỗ đang làm
  // nắm nền để kéo sơ đồ, như n8n
  const keo = useRef(null);
  const nam = (e) => { if (e.pointerType === "mouse" && e.button === 0 && !e.target.closest("button")) { const k = khung.current; keo.current = [e.clientX + k.scrollLeft, e.clientY + k.scrollTop]; k.setPointerCapture(e.pointerId); } };
  const ke_theo = (e) => { if (keo.current) { khung.current.scrollLeft = keo.current[0] - e.clientX; khung.current.scrollTop = keo.current[1] - e.clientY; } };

  const day = [], o = [], cong_day = (khoa, x1, y1, x2, y2, lop, sang) => {
    const d = duong(x1, y1, x2, y2);
    day.push(html`<g key=${khoa}><path class=${lop} d=${d} />${sang && html`
      <mask id=${"dut-" + khoa} maskUnits="userSpaceOnUse" x="0" y="0" width="100%" height="100%"><path class="khe" d=${d} /></mask>
      <g mask=${`url(#dut-${khoa})`}>${tia(d, Math.round(Math.hypot(x2 - x1, y2 - y1)), "ra-day")}</g>`}</g>`);
  };
  for (const { gd, giua, moc, bc, xong, co_bao_cao } of ke) {
   if (bc) {
    const cuoi = gd.findLast((g) => g.so), het = xong || co_bao_cao;  // đang sửa thêm thì báo cáo cũ vẫn mở được
    cong_day("bc" + moc, cuoi.x + cuoi.rong, giua, bc - O, giua, het ? "xong" : "");
    o.push(html`<button key=${"bc" + moc} class=${"sd-nut bc " + (het ? "xong" : "cho")} style=${`left: ${bc}px; top: ${giua}px`} disabled=${!het} onClick=${() => mo_hop({ loai: "bao_cao", moc })}>
      <span class="sd-o">${BT.bao_cao}<i class="sd-cong"></i></span><b>Báo cáo</b><small class="sd-tinh">${!het ? "Có khi xong hết" : co_bao_cao ? "Bấm để xem" : "Xem tóm tắt"}</small></button>`);
   }
   gd.forEach((g, i) => {
    const vi_tri = new Map();
    g.cot.forEach((c, k) => c.forEach((v) => vi_tri.set(v.ma, { x: g.x + LE + k * BUOC_X, y: giua + g.hang.get(v.ma) * HANG })));
    const co_sau = new Set([...g.noi.values()].flat()), mo = g.kieu !== "cho";
    for (const v of g.ds) {
      const p = vi_tri.get(v.ma), { kieu, chu, the, da } = tinh_viec(tt, v), t = tt.doi.find((x) => x.id === v.nguoi), sang = dang_sang(tt, v);
      const truoc = g.noi.get(v.ma), b = buoc_viec(tt, v), ten = t ? t.ten : "Chưa giao";
      for (const m of truoc) {
        const a = vi_tri.get(m), w = g.theo_ma.get(m);
        cong_day(m + "-" + v.ma, a.x + O, a.y, p.x - O, p.y, tinh_viec(tt, w).kieu, dang_sang(tt, w));
      }
      if (g.so && !truoc.length) cong_day("vao-" + v.ma, g.x, giua, p.x - O, p.y, mo ? "xong" : "");
      if (g.so && !co_sau.has(v.ma)) cong_day("ra-" + v.ma, p.x + O, p.y, g.x + g.rong, giua, kieu, sang);
      const phu = the ? "Bấm để quyết" : kieu === "ket" ? "Bị kẹt" : da ? `Đang chạy lệnh, đã ${da}` : b >= 0 ? `Bước ${b + 1}/4: ${BUOC[b]}` : chu[0].toUpperCase() + chu.slice(1);
      o.push(html`<button key=${v.ma} class=${`sd-nut ${kieu} ${t ? t.ai : ""}`} style=${`left: ${p.x}px; top: ${p.y}px`}
        title=${`#${v.ma} ${v.tieu_de}\n${ten}, ${chu}`} onClick=${() => the ? mo_the(the.id) : mo_viec(mo_hop, v)}>
        <span class="sd-o">${sang && html`<svg class="vien-tia" viewBox="0 0 84 84" aria-hidden="true">${VIEN.map((d) => tia(d, 147))}</svg>`}
          ${t ? html`<${AnhVai} ...${t} />` : "?"}<i class="sd-cong"></i><i class="sd-cong phai"></i>
          ${kieu === "xong" ? html`<i class="sd-goc">${BT.dau_tich}</i>` : ["doi", "ket"].includes(kieu) && html`<i class="sd-goc">!</i>`}</span>
        <b>${v.tieu_de}</b><small>#${v.ma} ${ten}</small>
        ${b >= 0 && html`<span class="sd-nac" aria-hidden="true">${BUOC.map((_, k) => html`<i key=${k} class=${k < b ? "qua" : k === b ? "day" : ""}></i>`)}</span>`}
        <small class="sd-tinh">${phu}</small></button>`);
    }
    if (!g.viec.length) {
      cong_day("vao-gd" + moc + "-" + g.so, g.x, giua, g.x + LE - O, giua, "");
      o.push(html`<span key=${"gd" + moc + "-" + g.so} class="sd-nut trong" style=${`left: ${g.x + LE}px; top: ${giua}px`}><span class="sd-o">${BT.cong}</span><b>Chưa có việc</b><small>Trưởng nhóm chia khi tới đây</small></span>`);
      if (gd[i + 1]?.so) cong_day("ra-gd" + moc + "-" + g.so, g.x + LE + O, giua, g.x + g.rong, giua, "");
    }
    if (!gd[i + 1]?.so) return;
    const qua = g.kieu === "xong", cung = !qua && gd[i + 1].kieu !== "cho", chu = qua ? `Đã qua ${g.ten}` : cung ? "Hai giai đoạn đang làm cùng lúc" : `Mở khi ${g.ten} xong`;
    cong_day("chot" + moc + "-" + g.so, g.x + g.rong, giua, gd[i + 1].x, giua, (qua ? "xong" : "") + " to");
    o.push(html`<i key=${"chot" + moc + "-" + g.so} class=${"sd-chot" + (qua ? " xong" : "")} style=${`left: ${g.x + g.rong + KHE / 2}px; top: ${giua}px`} role="img" aria-label=${chu} title=${chu}>${qua ? BT.dau_tich : cung ? BT.mui : BT.khoa}</i>`);
   });
  }

  return html`<section class="so-do-viec" aria-label="Sơ đồ việc">
    <div class="sd-cuon" ref=${khung} onPointerDown=${nam} onPointerMove=${ke_theo} onPointerUp=${() => { keo.current = null; }} onPointerCancel=${() => { keo.current = null; }}>
      ${!co_viec && html`<p class="trong-so-do">Chưa có việc nào. Bấm vào Trưởng nhóm rồi mô tả việc bạn muốn làm, các việc được chia sẽ hiện ở đây.</p>`}
      ${co_viec && html`<div class="sd-ban" style=${`width: ${rong}px; height: ${cao}px; zoom: ${z}`}>
        ${ke.map((k, i) => html`<h2 key=${"kh" + k.moc} class="sd-ten" style=${`left: ${k.x + 4}px; top: ${k.y - TEN_KH}px; max-width: ${Math.max(k.rong, 520)}px`} title=${k.ten}>
          ${k.moc >= 0 && html`<small>${i === ke.length - 1 && !k.xong ? "Đang làm" : ngay(k.luc)}</small>`}<b>${k.ten}</b></h2>`)}
        ${ke.map((k) => k.gd.map((g) => html`<section key=${k.moc + "-" + g.so} class=${"sd-khung " + g.kieu} style=${`left: ${g.x}px; top: ${k.y}px; width: ${g.rong}px; height: ${k.cao}px`} aria-label=${`${g.ten}, ${phu_giai_doan(g)}`}>
          <header><i>${g.kieu === "xong" ? BT.dau_tich : g.so || BT.gui}</i><span><b title=${g.ten}>${g.ten}</b><small>${phu_giai_doan(g)}</small></span></header>
          ${g.kieu === "lam" && html`<span class="thanh-muc xanh-duong"><i style=${`width: ${g.xong / g.viec.length * 100}%`}></i></span>`}
          ${g.an > 0 && html`<button class="nut nho trong" onClick=${() => chon_trang("bang_viec")}>${g.an} việc đã xong nữa</button>`}</section>`))}
        <svg aria-hidden="true" width=${rong} height=${cao}>${day}</svg>${o}</div>`}
    </div>
    ${co_viec && html`<div class="sd-phong"><button class="nut nho" aria-label="Thu nhỏ" title="Thu nhỏ" onClick=${() => dat_phong(Math.max(.2, z - .15))}>${BT.thu_nho}</button>
      <button class="nut nho" aria-label="Phóng to" title="Phóng to" onClick=${() => dat_phong(Math.min(1.6, z + .15))}>${BT.cong}</button>
      <button class="nut nho" onClick=${() => dat_phong(0)}>Vừa màn hình</button>${ke.length > 1 && html`<button class="nut nho" onClick=${() => dat_phong("ca")}>Cả dự án</button>`}<button class="nut nho" onClick=${toi_cho}>Tới chỗ đang làm</button></div>
    <p class="sd-chu-thich"><span><i class="xong"></i>Đã xong</span><span><i class="lam"></i>Đang làm</span><span><i class="doi"></i>Đợi bạn</span><span><i></i>Chưa tới</span></p>`}
  </section>`;
}

// Các việc khai trong kế hoạch chưa duyệt (t: thẻ duyet_ke_hoach). Chỉ để xem; sơ đồ rộng quá thì kéo ngang trong khung.
export function SoDoKeHoach({ tt, t }) {
  const gd = [...new Set(t.viec.map((v) => v.giai_doan))].sort((a, b) => a - b).map((so) => {
    const viec = t.viec.filter((v) => v.giai_doan === so);
    return { so, ten: t.ten_gd[so - 1] || "Giai đoạn " + so, viec, ...xep_giai_doan({ viec }) };
  });
  const nhieu = Math.max(...gd.flatMap((g) => g.cot.map((c) => c.length))), cao = TREN + nhieu * HANG + 8, giua = TREN + nhieu * HANG / 2 - 52;
  const day = [], o = [], ngay_ = t.viec.filter((v) => v.cho === "làm ngay").length;
  let x = 0;
  gd.forEach((g, i) => {
    g.x = x;
    const vt = new Map(g.cot.flatMap((c, k) => c.map((v) => [v.ma, [g.x + LE + k * BUOC_X, giua + g.hang.get(v.ma) * HANG]]))), co_sau = new Set([...g.noi.values()].flat());
    for (const v of g.ds) {
      const [vx, vy] = vt.get(v.ma), nguoi = tt.doi.find((y) => y.id === v.nguoi), truoc = g.noi.get(v.ma);
      for (const m of truoc) day.push(duong(vt.get(m)[0] + O, vt.get(m)[1], vx - O, vy));
      if (!truoc.length) day.push(duong(g.x, giua, vx - O, vy));
      if (!co_sau.has(v.ma)) day.push(duong(vx + O, vy, g.x + g.rong, giua));
      o.push(html`<div key=${v.ma} class=${"sd-nut " + (v.cho === "làm ngay" ? "lam" : "cho")} style=${`left: ${vx}px; top: ${vy}px`}>
        <span class="sd-o">${nguoi ? html`<${AnhVai} ...${nguoi} />` : "?"}<i class="sd-cong"></i><i class="sd-cong phai"></i></span>
        <b title=${v.tieu_de}>${v.tieu_de}</b><small>Việc ${v.ma}, ${nguoi ? nguoi.ten : "chưa có người"}</small><small class="sd-tinh">${v.cho[0].toUpperCase() + v.cho.slice(1)}</small></div>`);
    }
    x += g.rong + KHE;
    if (gd[i + 1]) day.push(duong(g.x + g.rong, giua, x, giua));
  });
  return html`<p><b>Chia việc:</b> ${ngay_} việc làm ngay${ngay_ < t.viec.length && `, ${t.viec.length - ngay_} việc phải đợi`}.</p>
    <div class="sd-kh" role="group" aria-label="Sơ đồ chia việc" tabindex="0"><div class="sd-ban" style=${`width: ${x - KHE}px; height: ${cao}px; zoom: .85`}>
      ${gd.map((g) => html`<section key=${g.so} class="sd-khung" style=${`left: ${g.x}px; top: 0; width: ${g.rong}px; height: ${cao}px`} aria-label=${g.ten}>
        <header><i>${g.so}</i><span><b title=${g.ten}>${g.ten}</b><small>${g.viec.length} việc</small></span></header></section>`)}
      <svg aria-hidden="true" width=${x - KHE} height=${cao}>${day.map((d) => html`<path key=${d} d=${d} />`)}</svg>${o}</div></div>`;
}

const DAU = { xong: "✓", doi: "!", ket: "!" };

export function KeHoach({ tt, mo_hop }) {
  const ds = viec_ke_hoach(tt), { xong, chua_giao } = tt.tien_do, tong = ds.length + chua_giao;
  return html`<section class="ke-hoach-ben" aria-label="Kế hoạch">
    <h2>Kế hoạch</h2>
    <p>${tong ? `Xong ${xong} trên ${tong} việc` : "Chưa có việc nào. Nhắn Trưởng nhóm việc bạn muốn làm."}</p>
    ${tong > 0 && html`<span class="thanh-muc xanh-duong"><i style=${`width: ${xong / tong * 100}%`}></i></span>`}
    <ol>${ds.map((v) => {
      const { kieu, chu, the } = tinh_viec(tt, v);
      return html`<li key=${v.ma}><button class=${"buoc " + kieu} onClick=${() => mo_viec(mo_hop, v)}><i aria-hidden="true">${DAU[kieu]}</i>
        <span><b>${v.tieu_de}</b><small>${[v.nguoi && ten_nguoi(tt, v.nguoi), the ? "đợi bạn quyết" : chu[0].toLowerCase() + chu.slice(1)].filter(Boolean).join(", ")}</small></span></button></li>`;
    })}</ol>
    ${chua_giao > 0 && html`<p>Còn ${chua_giao} bước trong kế hoạch chưa giao.</p>`}
  </section>`;
}
