// Các khu thêm vào phòng: cabin tập trung, góc đọc sách, góc máy in, và một khoảng trống để nhảy, tập cho đỡ mỏi. Vật cản và chỗ đứng gài vào layout.ts, đồ đạc gài vào zones.ts (vite.config.mjs).
import type { Kit } from '../src/office/furniture/kit.ts';
import { PALETTE as M } from '../src/office/materials.ts';

const PI = Math.PI;
type Diem = { x: number; z: number };
type Viec = 'nhay' | 'read' | 'laptop' | 'goi_dien';
const RONG = 1.24, SAU = 1.22, CABIN = [-4.53, -3.28].map((x) => ({ x, z: -8.38 }));
const GHE = [{ x: 3.6, z: -6.95, yaw: 0.75 }, { x: 5.2, z: -6.95, yaw: -0.1 }], BAN = { x: 4.42, z: -7.3 }, DEN = { x: 2.85, z: -7.6 }, KE = { x: 4.7, z: -8.8 };
const MAY_IN = { x: 10.75, z: -2.65 }, TU = { x: 11.7, z: -2.7 }, THUNG = { x: 12.4, z: -2.7 }, VACH = { x: 11.5, z: -3.08 };

/** [x, z, rộng, sâu, tên] */
export const VAT_CAN: [number, number, number, number, string][] = [
  ...CABIN.map((c, i): [number, number, number, number, string] => [c.x, c.z, RONG, SAU, `cabin-${i}`]),
  ...GHE.map((g, i): [number, number, number, number, string] => [g.x, g.z, 0.84, 0.84, `ghe-doc-${i}`]),
  [BAN.x, BAN.z, 0.46, 0.46, 'ban-doc'], [DEN.x, DEN.z, 0.3, 0.3, 'den-doc'], [KE.x, KE.z, 2, 0.36, 'ke-thap'],
  [MAY_IN.x, MAY_IN.z, 0.72, 0.66, 'may-in'], [TU.x, TU.z, 0.9, 0.5, 'tu-ho-so'], [THUNG.x, THUNG.z, 0.36, 0.36, 'thung-giay'], [VACH.x, VACH.z, 2.7, 0.08, 'vach-may-in'],
];
/** Vách kính của cabin, vẽ chung với vách kính phòng họp. */
export const KINH = [CABIN[0].x - RONG / 2, (CABIN[0].x + CABIN[1].x) / 2, CABIN[1].x + RONG / 2].map((x) => ({ minX: x - 0.01, maxX: x + 0.01, minZ: -8.98, maxZ: CABIN[0].z + SAU / 2, tag: 'cabin' }));
/** Hai hàng so le để nhìn từ góc mặc định không ai che ai. */
const CHO_NHAY = [[7.1, 7.4], [9.1, 7.4], [11.1, 7.4], [7.4, 5.7], [9.4, 5.7], [11.4, 5.7]];
/** Chỗ đứng: tên, chỗ, hướng, việc, ở bao lâu (giây). */
export const CHO_DUNG: [string, Diem, number, Viec, [number, number]][] = [
  ...CHO_NHAY.map(([x, z], i): [string, Diem, number, Viec, [number, number]] => [`nhay-${i + 1}`, { x, z }, 0.38, 'nhay', [18, 24]]),
  ['may-in', { x: MAY_IN.x - 0.65, z: MAY_IN.z + 0.9 }, 2.45, 'read', [6, 10]],
];
/** Chỗ ngồi: tên, ghế, độ cao mặt ngồi, hướng, chỗ đi tới, việc, ở bao lâu. */
export const CHO_NGOI: [string, Diem, number, number, Diem, Viec, [number, number]][] = [
  ...CABIN.map((c, i): [string, Diem, number, number, Diem, Viec, [number, number]] => [`cabin-${i + 1}`, { x: c.x, z: c.z - 0.04 }, 0.42, 0, { x: c.x, z: c.z + SAU / 2 + 0.35 }, i ? 'laptop' : 'goi_dien', [14, 24]]),
  ...GHE.map((g, i): [string, Diem, number, number, Diem, Viec, [number, number]] => [`doc-${i + 1}`, g, 0.42, g.yaw, { x: g.x + Math.sin(g.yaw) * 1.1, z: g.z + Math.cos(g.yaw) * 1.1 }, 'read', [14, 24]]),
];

function cabin(kit: Kit) {
  CABIN.forEach((c, i) => {
    const mau = i ? M.mustard : M.teal, sau = c.z - SAU / 2, truoc = c.z + SAU / 2;
    kit.box('fabric', mau, RONG - 0.04, 2.58, 0.07, c.x, 1.3, sau + 0.04);
    for (const y of [0.95, 1.55]) kit.box('matte', M.graphite, RONG - 0.1, 0.012, 0.004, c.x, y, sau + 0.078, { cast: false, detail: true });
    kit.box('fabric', M.graphiteSoft, RONG - 0.06, 0.02, SAU, c.x, 0.012, c.z, { cast: false });
    kit.rbox('satin', M.graphite, RONG, 0.06, SAU, 0.02, c.x, 2.62, c.z);
    for (const s of [-1, 1]) kit.box('satin', M.graphite, 0.045, 0.22, SAU, c.x + s * (RONG / 2 - 0.02), 2.49, c.z);
    kit.box('glow', '#ffe2b0', RONG - 0.4, 0.02, 0.1, c.x, 2.58, c.z + 0.1, { cast: false });
    for (const s of [-1, 1]) kit.box('satin', M.graphite, 0.035, 2.4, 0.04, c.x + s * (RONG / 2 - 0.02), 1.2, truoc - 0.025);
    // Ghế băng sát vách và kệ nhỏ để ly
    kit.rbox('satin', M.oak, RONG - 0.12, 0.3, 0.52, 0.02, c.x, 0.16, c.z - 0.26);
    kit.rbox('fabric', M.cream, RONG - 0.14, 0.11, 0.54, 0.04, c.x, 0.36, c.z - 0.25);
    kit.rbox('satin', M.oak, 0.2, 0.035, 0.42, 0.01, c.x - RONG / 2 + 0.14, 0.78, c.z + 0.28);
    kit.cyl('ceramic', M.cream, 0.035, 0.03, 0.08, c.x - RONG / 2 + 0.14, 0.838, c.z + 0.34, { seg: 12, detail: true });
  });
}

function goc_doc(kit: Kit) {
  kit.cyl('fabric', M.sageDark, 1.5, 1.5, 0.012, 4.4, 0.006, -6.75, { seg: 48, cast: false });
  kit.cyl('fabric', M.cream, 1.36, 1.36, 0.014, 4.4, 0.008, -6.75, { seg: 48, cast: false });
  GHE.forEach((g, i) => {
    const mau = i ? M.terracotta : M.teal;
    kit.push(g.x, 0, g.z, g.yaw);
    for (const a of [-1, 1]) for (const b of [-1, 1]) kit.cyl('satin', M.walnut, 0.024, 0.016, 0.18, a * 0.3, 0.09, b * 0.28, { seg: 8, cast: false });
    kit.rbox('fabric', mau, 0.8, 0.16, 0.74, 0.05, 0, 0.25, 0);
    kit.rbox('fabric', M.cream, 0.6, 0.12, 0.6, 0.05, 0, 0.37, 0.05);
    kit.rbox('fabric', mau, 0.78, 0.95, 0.15, 0.07, 0, 0.75, -0.33, { rx: -0.12 });
    for (const s of [-1, 1]) { kit.rbox('fabric', mau, 0.12, 0.36, 0.7, 0.05, s * 0.36, 0.42, 0.02); kit.rbox('fabric', mau, 0.1, 0.5, 0.26, 0.05, s * 0.36, 0.92, -0.26, { rx: -0.12 }); }
    kit.pop();
  });
  // Bàn tròn: sách và tách trà
  kit.cyl('satin', M.oak, 0.24, 0.24, 0.03, BAN.x, 0.5, BAN.z, { seg: 24 });
  kit.cyl('metal', M.graphite, 0.02, 0.02, 0.48, BAN.x, 0.25, BAN.z, { seg: 8 });
  kit.cyl('metal', M.graphite, 0.15, 0.16, 0.02, BAN.x, 0.02, BAN.z, { seg: 18, cast: false });
  kit.box('matte', M.books[2], 0.2, 0.035, 0.15, BAN.x - 0.06, 0.533, BAN.z, { ry: 0.3, detail: true });
  kit.cyl('ceramic', M.cream, 0.035, 0.028, 0.07, BAN.x + 0.12, 0.55, BAN.z + 0.05, { seg: 12, detail: true });
  // Đèn cây
  kit.cyl('metal', M.graphite, 0.14, 0.16, 0.03, DEN.x, 0.015, DEN.z, { seg: 18, cast: false });
  kit.cyl('metal', M.graphite, 0.014, 0.014, 1.5, DEN.x, 0.76, DEN.z, { seg: 8 });
  kit.cyl('glow', '#ffdca8', 0.13, 0.2, 0.26, DEN.x, 1.58, DEN.z, { seg: 20 });
  // Kệ thấp dưới cửa sổ
  for (const y of [0.05, 0.38, 0.7]) kit.box('satin', M.walnut, 2, 0.035, 0.34, KE.x, y, KE.z);
  for (const k of [-1, -1 / 3, 1 / 3, 1]) kit.box('satin', M.walnut, 0.035, 0.68, 0.34, KE.x + k * 0.982, 0.36, KE.z);
  kit.box('satin', M.walnutDark, 2, 0.68, 0.02, KE.x, 0.36, KE.z - 0.16);
  for (let i = 0; i < 42; i++) {
    const hang = i % 2, cot = (i >> 1) % 21; if ((i * 7) % 11 === 3) continue;
    const cao = 0.2 + ((i * 5) % 4) * 0.018;
    kit.box('matte', M.books[(i * 5) % M.books.length], 0.055, cao, 0.2, KE.x - 0.93 + cot * 0.091 + (cot > 6 ? 0.01 : 0), (hang ? 0.4 : 0.07) + cao / 2, KE.z + 0.03, { cast: false });
  }
  kit.cyl('ceramic', M.terracotta, 0.08, 0.06, 0.12, KE.x + 0.75, 0.78, KE.z, { seg: 12 });
  kit.ico('foliage', M.foliage[1], 0.13, KE.x + 0.75, 0.92, KE.z, { detail1: true });
}

function goc_may_in(kit: Kit) {
  // Vách thấp bọc nỉ, đồ xếp quay lưng vào vách
  kit.rbox('fabric', M.teal, 2.7, 1.25, 0.07, 0.02, VACH.x, 0.7, VACH.z);
  kit.box('satin', M.graphite, 2.72, 0.04, 0.08, VACH.x, 1.34, VACH.z);
  for (const s of [-1, 1]) kit.box('satin', M.graphite, 0.05, 0.08, 0.36, VACH.x + s * 1.2, 0.04, VACH.z, { cast: false });
  for (const [x, m] of [[-0.05, M.cream], [0.33, M.mustard], [0.72, M.cream]] as [number, string][]) kit.box('matte', m, 0.26, 0.34, 0.006, VACH.x + x, 1.08, VACH.z + 0.04, { cast: false });
  // Máy in to: thân, hai khay giấy, khe giấy ra, nắp quét, màn hình
  kit.push(MAY_IN.x, 0, MAY_IN.z);
  kit.rbox('satin', M.plasticWhite, 0.68, 0.72, 0.6, 0.03, 0, 0.4, 0);
  for (const y of [0.2, 0.44]) { kit.box('satin', M.cream, 0.6, 0.2, 0.012, 0, y, 0.302, { cast: false }); kit.box('matte', M.graphite, 0.18, 0.025, 0.012, 0, y + 0.05, 0.309, { cast: false }); }
  kit.box('matte', M.charcoal, 0.56, 0.16, 0.5, -0.04, 0.84, 0.02);
  kit.box('matte', '#ffffff', 0.3, 0.02, 0.36, -0.06, 0.8, 0.12, { cast: false });
  for (const [x, z] of [[-0.3, -0.26], [0.3, -0.26], [-0.3, 0.24]]) kit.box('satin', M.plasticWhite, 0.07, 0.2, 0.07, x, 0.86, z);
  kit.rbox('satin', M.graphite, 0.68, 0.16, 0.6, 0.025, 0, 1.03, 0);
  kit.rbox('satin', M.plasticWhite, 0.5, 0.07, 0.42, 0.02, -0.06, 1.14, -0.04);
  kit.box('satin', M.charcoal, 0.24, 0.15, 0.025, 0.2, 1.17, 0.27, { rx: -0.6 });
  kit.box('glow', '#7fc8f0', 0.2, 0.11, 0.004, 0.2, 1.177, 0.283, { rx: -0.6, cast: false });
  kit.pop();
  // Tủ hồ sơ thấp, giấy và khay
  kit.rbox('satin', M.oak, 0.88, 0.8, 0.46, 0.02, TU.x, 0.42, TU.z);
  for (const a of [-1, 1]) for (const y of [0.24, 0.6]) { kit.box('satin', M.cream, 0.41, 0.33, 0.012, TU.x + a * 0.215, y, TU.z + 0.232, { cast: false }); kit.box('metal', M.graphite, 0.12, 0.018, 0.02, TU.x + a * 0.215, y + 0.08, TU.z + 0.245, { cast: false }); }
  for (let i = 0; i < 3; i++) kit.box('matte', i % 2 ? '#e8eef2' : '#ffffff', 0.24, 0.06, 0.32, TU.x - 0.25, 0.85 + i * 0.062, TU.z, { ry: (i - 1) * 0.06 });
  [M.books[0], M.books[3], M.books[5], M.books[7]].forEach((m, i) => kit.box('satin', m, 0.07, 0.3, 0.26, TU.x + 0.1 + i * 0.08, 0.97, TU.z));
  // Thùng giấy bỏ
  kit.cyl('satin', M.teal, 0.17, 0.14, 0.46, THUNG.x, 0.23, THUNG.z, { seg: 18 });
  for (const [a, b] of [[-0.05, 0.03], [0.06, -0.02], [0, 0.07]]) kit.ico('matte', '#ffffff', 0.07, THUNG.x + a, 0.47, THUNG.z + b, { cast: false });
}

export function dung_khu(kit: Kit) { cabin(kit); goc_doc(kit); goc_may_in(kit); }
