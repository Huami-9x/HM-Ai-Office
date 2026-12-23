// Ánh sáng theo giờ trong ngày. Tệp này chỉ tính số, đèn thật ở anh-sang.tsx.
// nang: độ mạnh nắng (đêm là trăng), huong: 0 độ từ tường sau, 90 độ từ tường trái có cửa sổ, cao: độ cao mặt trời,
// nen, troi, moi_truong: ánh sáng chung trong phòng, den: 0 tắt, 1 sáng hết.
const DEM = { nang: 0.7, mau_nang: '#a9bfff', huong: 112, cao: 39, nen: 0.2, troi: 0.45, moi_truong: 0.25, den: 1, mau_troi: '#1d2a4a' };
const NGAY = { nang: 3.3, mau_nang: '#ffe2c2', huong: 112, cao: 39, nen: 0.32, troi: 1.05, moi_truong: 0.55, den: 0, mau_troi: '#ffffff' };
const MOC = [
  [0, DEM], [4.5, DEM],
  [6, { nang: 4.6, mau_nang: '#ffb48c', huong: 40, cao: 17, nen: 0.22, troi: 0.6, moi_truong: 0.33, den: 0.6, mau_troi: '#eda98f' }],
  [8, { nang: 3.9, mau_nang: '#ffdcb0', huong: 58, cao: 30, nen: 0.29, troi: 0.85, moi_truong: 0.46, den: 0, mau_troi: '#fff6ea' }],
  [12, { nang: 3.6, mau_nang: '#fff3e0', huong: 80, cao: 62, nen: 0.36, troi: 1.15, moi_truong: 0.6, den: 0, mau_troi: '#ffffff' }],
  [16, NGAY],
  [18, { nang: 6.4, mau_nang: '#ff9350', huong: 108, cao: 17, nen: 0.22, troi: 0.58, moi_truong: 0.33, den: 0.55, mau_troi: '#ff9f70' }],
  [19.5, DEM], [24, DEM],
];
const kenh = (mau, i) => parseInt(mau.slice(1 + i * 2, 3 + i * 2), 16);
const pha = (a, b, k) => typeof a === 'number' ? a + (b - a) * k
  : '#' + [0, 1, 2].map((i) => Math.round(pha(kenh(a, i), kenh(b, i), k)).toString(16).padStart(2, '0')).join('');

/** @param {number} gio 0 tới 24 */
export function anh_sang(gio) {
  const i = Math.max(1, MOC.findIndex(([g]) => g >= gio)), [g0, a] = MOC[i - 1], [g1, b] = MOC[i];
  return /** @type {typeof DEM} */ (Object.fromEntries(Object.keys(DEM).map((k) => [k, pha(a[k], b[k], (gio - g0) / (g1 - g0))])));
}

/** Giờ đang hiện trong cảnh. "vong_gio": mỗi tiếng đồng hồ là một ngày, đầu giờ là 6 giờ sáng. Còn lại theo app: chủ đề sáng là ban ngày, tối là ban đêm.
 * @param {string} kieu @param {Date} luc @param {boolean} toi */
export function gio_canh(kieu, luc, toi) {
  const trong_gio = luc.getMinutes() + luc.getSeconds() / 60 + luc.getMilliseconds() / 60000;
  if (kieu === 'gio_that') return luc.getHours() + trong_gio / 60;
  if (kieu === 'vong_gio') return (6 + trong_gio / 60 * 24) % 24;
  return toi ? 0 : 16;
}
