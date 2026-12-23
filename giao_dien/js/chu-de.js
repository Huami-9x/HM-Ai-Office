// Áp chủ đề lên <html>: data-chu-de và data-loai. "Theo hệ thống" nghe Windows đổi sáng/tối ngay lập tức.
const truy_van = window.matchMedia("(prefers-color-scheme: dark)");
let hien_tai = null;

export function ap_dung(gd) {
  hien_tai = gd;
  const toi = gd.che_do === "toi" || (gd.che_do === "he_thong" && truy_van.matches);
  const goc = document.documentElement;
  goc.dataset.chuDe = toi ? gd.chu_de_toi : gd.chu_de_sang;
  goc.dataset.loai = toi ? "toi" : "sang";
  goc.classList.toggle("thu-gon", !!gd.thu_gon_thanh_ben);
}
truy_van.addEventListener("change", () => { if (hien_tai) { ap_dung(hien_tai); to_cua_so(); } });

// Thanh tiêu đề cửa sổ (và thanh trên của trình duyệt điện thoại) lấy đúng màu thanh bên đang hiện, nên chủ đề nào cũng khớp.
export function to_cua_so() {
  const so = (mau) => mau.match(/[\d.]+/g).map(Number), o = getComputedStyle(document.querySelector(".thanh-ben") || document.body);
  let nen = so(o.backgroundColor);
  if (nen[3] === 0) nen = so(getComputedStyle(document.body).backgroundColor);
  const gui = () => window.pywebview.api.mau_cua_so(nen.slice(0, 3), so(o.color).slice(0, 3));
  document.querySelector('meta[name="theme-color"]').content = `rgb(${nen.slice(0, 3)})`;
  if (window.pywebview && window.pywebview.api && window.pywebview.api.mau_cua_so) gui();
  else window.addEventListener("pywebviewready", gui, { once: true });  // chỉ có trong cửa sổ riêng của app
}

// Mẫu màu để xem trước trong Cài đặt: nền, mặt, viền, chữ, nhấn
export const MAU_THU = {
  thuy_mac: ["#F8F5EC", "#FDFBF5", "#A8281F", "#23221F", "#2B2A27"],
  cung_dinh: ["#FBF4E4", "#FFFCF4", "#D9A441", "#33160F", "#A3171A"],
  thanh_hoa: ["#F3F8FD", "#FFFFFF", "#8FB2DE", "#10274A", "#1B4B9B"],
  thuy_mac_toi: ["#161715", "#1F211E", "#E8877A", "#ECE8DC", "#E9E3D2"],
  cung_dinh_toi: ["#1C0E0C", "#29150F", "#9A6B2A", "#F8E6C4", "#E7B85A"],
  thanh_hoa_toi: ["#0C1830", "#13233F", "#3F689F", "#EAF2FC", "#8FB8F5"],
  dong_ho: ["#F6EEDC", "#FFFBF0", "#F9F0D9", "#1F1A14", "#B5301C"],
  dong_son: ["#EDF1EC", "#FBFCFA", "#C99A4B", "#14261F", "#1F5B4C"],
  pho_hoi: ["#FCF3DC", "#FFFCF3", "#F2C15A", "#3A1D10", "#1F6A5E"],
  dong_ho_toi: ["#17120D", "#221B14", "#3A2D1D", "#F4E7CB", "#F0846B"],
  dong_son_toi: ["#0E1614", "#16211E", "#1B352E", "#ECE6D3", "#D9A75A"],
  pho_hoi_toi: ["#141627", "#1D2036", "#1F2343", "#FBEBCB", "#F2B34C"],
  van_phong_sang: ["#FBF7F0", "#FFFFFF", "#EADFCF", "#2A2522", "#1D4ED8"],
  giay: ["#F6F4EF", "#FFFFFF", "#E4E0D8", "#1F2328", "#0F766E"],
  trang: ["#F7F8FA", "#FFFFFF", "#E3E6EB", "#111827", "#2563EB"],
  xanh_sang: ["#EEF5FB", "#FFFFFF", "#D3E3F1", "#0F2233", "#0369A1"],
  sepia: ["#F4ECDD", "#FBF6EC", "#E2D3B8", "#3B2F22", "#9A3412"],
  van_phong_toi: ["#16130F", "#211D18", "#3A332B", "#EDE6DD", "#7AA2FF"],
  than_chi: ["#15171A", "#1E2125", "#2E3238", "#E7E9EC", "#8AB4FF"],
  tim_dem: ["#17142A", "#211D38", "#342E52", "#ECE8FA", "#B9A2FF"],
  xanh_dem: ["#0D1726", "#142236", "#22344D", "#E3ECF7", "#5EC2F2"],
  reu_rung: ["#111A15", "#18241D", "#26382D", "#E4EEE6", "#7DD3A0"],
};
