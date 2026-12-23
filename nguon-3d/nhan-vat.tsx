// Kho 42 nhân vật 3D dựng theo bộ ảnh chibi giao_dien/anh-vai, tên trùng tên ảnh. Không dùng mô hình tải về, mọi khối đều sinh bằng code.
// Mỗi nhân vật là một dòng trong KHO: kiểu tóc, áo, phụ kiện, màu. Khớp xương và chuyển động vẫn của agent-office-3d.
import { isValidElement, useLayoutEffect, useMemo, useRef, type ReactNode, type RefObject } from 'react';
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

type Toc = 'ngan' | 'roi' | 'vuot' | 'vuot_lech' | 'bob' | 'dai' | 'luon' | 'duoi_ngua' | 'bui' | 'bui_thap' | 'hai_bui';
type Ao = 'so_mi' | 'len' | 'vest' | 'khoac' | 'gile' | 'hoodie' | 'yem';
interface Nv { ten: string; toc: Toc; mt: string; nu?: boolean; cuoi?: boolean; ao: Ao; mau: string; trong?: string; quan: string; giay: string; mu?: ['be_re' | 'luoi_trai' | 'nguoc', string]; pk?: ('kinh' | 'tai_nghe' | 'tai_nghe_co' | 'kep' | 'bac')[]; da?: string; tay?: string; cv?: string; tn?: string; kep1?: string; vay?: boolean }
export const KHO: Record<string, Nv> = {
  'quan-ly-du-an-it-pm': { ten: 'Quản lý dự án', toc: 'duoi_ngua', mt: '#5c3a27', nu: true, cuoi: true, ao: 'so_mi', mau: '#8fbbe8', quan: '#2b3350', giay: '#2b3350' },
  'lap-trinh-vien-full-stack': { ten: 'Lập trình viên', toc: 'roi', mt: '#5b3b2a', cuoi: true, ao: 'len', mau: '#b39ad6', trong: '#8fd0bf', quan: '#5b6b86', giay: '#f4f1ea', pk: ['kinh'] },
  'thiet-ke-ui-ux': { ten: 'Thiết kế UI-UX', toc: 'bob', mt: '#2b2527', nu: true, ao: 'len', mau: '#cdb0dd', trong: '#f0c6d4', quan: '#93c7ae', giay: '#f0b9bd', mu: ['be_re', '#efa9b0'] },
  'kiem-thu-phan-mem-qa': { ten: 'Kiểm thử', toc: 'roi', mt: '#6a4229', cuoi: true, ao: 'gile', mau: '#7c6a49', trong: '#f3e7d2', quan: '#a89474', giay: '#8a6a48', pk: ['tai_nghe_co'] },
  'chuyen-vien-noi-dung': { ten: 'Nội dung', toc: 'ngan', mt: '#a56c41', cuoi: true, ao: 'khoac', mau: '#93cbb6', trong: '#fbf4ea', quan: '#c9a982', giay: '#f4f1ea' },
  'ky-su-du-lieu': { ten: 'Kỹ sư dữ liệu', toc: 'bui', mt: '#38261f', nu: true, cuoi: true, ao: 'khoac', mau: '#446a99', trong: '#ffffff', quan: '#2a3145', giay: '#f7f7f5' },
  'phan-tich-kinh-doanh': { ten: 'Phân tích kinh doanh', toc: 'bob', mt: '#432c22', nu: true, ao: 'vest', mau: '#2c3a5e', trong: '#f8efe0', quan: '#d9c5a2', giay: '#c79f72', pk: ['kinh'] },
  'tong-giam-doc-ceo': { ten: 'Tổng giám đốc', toc: 'vuot', mt: '#2c2220', ao: 'vest', mau: '#3a3247', trong: '#ffffff', quan: '#3a3247', giay: '#221d28' },
  'tu-van-telesales': { ten: 'Telesales', toc: 'bob', mt: '#4d3226', nu: true, cuoi: true, ao: 'vest', mau: '#d9a9c6', trong: '#fdf5e8', quan: '#8d7f97', giay: '#f4f1ea', pk: ['tai_nghe'] },
  'ky-su-ai': { ten: 'Kỹ sư AI', toc: 'roi', mt: '#262833', cuoi: true, ao: 'hoodie', mau: '#33497c', trong: '#eef2f8', quan: '#39415a', giay: '#f7f7f5', pk: ['tai_nghe_co'] },
  'thiet-ke-do-hoa': { ten: 'Thiết kế đồ họa', toc: 'hai_bui', mt: '#b87840', nu: true, cuoi: true, ao: 'yem', mau: '#cfb285', trong: '#fbf0dc', quan: '#cfb285', giay: '#f4f1ea', pk: ['kep'] },
  'van-hanh-don-hang': { ten: 'Vận hành đơn hàng', toc: 'ngan', mt: '#54382a', ao: 'gile', mau: '#2f8285', trong: '#f3e7d2', quan: '#3b3c42', giay: '#6d4a33', mu: ['luoi_trai', '#3c9294'], pk: [] },
  'cham-soc-khach-hang': { ten: 'Chăm sóc khách hàng', toc: 'bui_thap', mt: '#5a3c2c', nu: true, ao: 'len', mau: '#a9d8c2', trong: '#eef5ec', quan: '#7fae9b', giay: '#f4f1ea', pk: ['tai_nghe'], tn: '#c4e4d6' },
  'chay-quang-cao-ads': { ten: 'Chạy quảng cáo', toc: 'roi', mt: '#8a5a3a', cuoi: true, ao: 'khoac', mau: '#ef8e84', tay: '#7cc4b8', trong: '#f3e8d6', quan: '#e6d8c0', giay: '#f0a898' },
  'chuyen-vien-kinh-doanh': { ten: 'Kinh doanh', toc: 'vuot_lech', mt: '#4a2f24', cuoi: true, ao: 'vest', mau: '#26324f', trong: '#ffffff', quan: '#26324f', giay: '#1d2130', cv: '#161b2b' },
  'chuyen-vien-phap-che': { ten: 'Pháp chế', toc: 'bui_thap', mt: '#3d2a24', nu: true, ao: 'vest', mau: '#28304a', trong: '#ffffff', quan: '#28304a', giay: '#22242e' },
  'chuyen-vien-pr': { ten: 'PR', toc: 'bob', mt: '#3f2a22', nu: true, ao: 'vest', mau: '#ee8b78', trong: '#fbe6d8', quan: '#ee8b78', giay: '#f6ded0' },
  'chuyen-vien-seo': { ten: 'SEO', toc: 'vuot_lech', mt: '#2b2726', cuoi: true, ao: 'vest', mau: '#1f5a5c', trong: '#ffffff', quan: '#26272c', giay: '#6d4631', pk: ['kinh'] },
  'chuyen-vien-thue': { ten: 'Thuế', toc: 'bui_thap', mt: '#6b4530', nu: true, ao: 'vest', mau: '#2d4a80', trong: '#ffffff', quan: '#2d4a80', giay: '#2b2f45' },
  'chuyen-vien-tuyen-dung': { ten: 'Tuyển dụng', toc: 'ngan', mt: '#7d4f35', cuoi: true, ao: 'vest', mau: '#aeb0e0', trong: '#fbf0e4', quan: '#aeb0e0', giay: '#9d8fb5' },
  'dao-tao-phat-trien': { ten: 'Đào tạo', toc: 'vuot_lech', mt: '#4a342a', ao: 'len', mau: '#8c5a34', trong: '#2f3b5a', quan: '#cdb48c', giay: '#6b4630', pk: ['kinh'] },
  'giam-doc-cong-nghe-cto': { ten: 'Giám đốc công nghệ', toc: 'vuot', mt: '#2a2524', ao: 'vest', mau: '#233553', trong: '#6b7078', quan: '#26282e', giay: '#33363d', pk: ['kinh'] },
  'giam-doc-kinh-doanh': { ten: 'Giám đốc kinh doanh', toc: 'vuot_lech', mt: '#4a3026', cuoi: true, ao: 'vest', mau: '#1f6468', trong: '#ffffff', quan: '#1f6468', giay: '#5a3a2a', cv: '#3aa39c' },
  'giam-doc-marketing-cmo': { ten: 'Giám đốc marketing', toc: 'bob', mt: '#7a4a30', nu: true, cuoi: true, ao: 'vest', mau: '#e8654e', trong: '#fbeadb', quan: '#e8654e', giay: '#c9503d' },
  'giam-doc-tai-chinh-cfo': { ten: 'Giám đốc tài chính', toc: 'vuot_lech', mt: '#2c2523', ao: 'vest', mau: '#232c47', trong: '#ffffff', quan: '#232c47', giay: '#1d2130', cv: '#d8a63c', pk: ['bac'] },
  'giam-doc-van-hanh-coo': { ten: 'Giám đốc vận hành', toc: 'bob', mt: '#2a2326', nu: true, ao: 'vest', mau: '#b9a0d8', trong: '#fbf4e6', quan: '#b9a0d8', giay: '#e6d8e8' },
  'hanh-chinh-van-phong': { ten: 'Hành chính', toc: 'bob', mt: '#6a4a3a', nu: true, ao: 'khoac', mau: '#c9b0dc', trong: '#fbf6ea', quan: '#9fd6c6', giay: '#f3d9d4', vay: true, kep1: '#f3a9c0' },
  'ke-toan-tong-hop': { ten: 'Kế toán', toc: 'bob', mt: '#7d5138', nu: true, cuoi: true, ao: 'khoac', mau: '#8cc5bb', trong: '#fbf3e6', quan: '#3c3436', giay: '#6d4a3a', pk: ['kinh'] },
  'kiem-soat-rui-ro': { ten: 'Kiểm soát rủi ro', toc: 'ngan', mt: '#3a2822', ao: 'vest', mau: '#27365c', trong: '#ffffff', quan: '#27365c', giay: '#5a3a2a', cv: '#b23a3a' },
  'kiem-toan-noi-bo': { ten: 'Kiểm toán', toc: 'ngan', mt: '#4a3026', ao: 'gile', mau: '#36435f', trong: '#ffffff', quan: '#2b2f3b', giay: '#5a3a2a', cv: '#d0a04a', pk: ['kinh'] },
  'ky-su-he-thong-devops': { ten: 'Hệ thống', toc: 'ngan', mt: '#2c2523', ao: 'gile', mau: '#3f78b5', trong: '#24304e', quan: '#232c42', giay: '#4a5a70', pk: ['tai_nghe'], tn: '#2c3440' },
  'luong-thuong-phuc-loi': { ten: 'Lương thưởng', toc: 'bob', mt: '#4a3028', nu: true, cuoi: true, ao: 'vest', mau: '#c4a8de', trong: '#fdf6ea', quan: '#eadcc5', giay: '#8a5a44', kep1: '#f3a9c0' },
  'phan-tich-dau-tu': { ten: 'Phân tích đầu tư', toc: 'vuot_lech', mt: '#3a2a22', ao: 'gile', mau: '#27406a', trong: '#ffffff', quan: '#23262f', giay: '#7a4a30' },
  'phat-trien-doi-tac-bd': { ten: 'Phát triển đối tác', toc: 'vuot', mt: '#4a3226', ao: 'vest', mau: '#27444f', trong: '#ffffff', quan: '#27444f', giay: '#5a3a2a' },
  'quan-ly-nhan-su-hr': { ten: 'Nhân sự', toc: 'dai', mt: '#4a3028', nu: true, cuoi: true, ao: 'so_mi', mau: '#c3a6dd', quan: '#8d7fa8', giay: '#f4f1ea', kep1: '#f08aa5' },
  'quan-ly-san-tmdt': { ten: 'Sàn TMĐT', toc: 'roi', mt: '#6a4430', cuoi: true, ao: 'khoac', mau: '#2f4a6e', trong: '#ffffff', quan: '#cdb48c', giay: '#f7f7f5' },
  'quan-tri-mang-xa-hoi': { ten: 'Mạng xã hội', toc: 'luon', mt: '#b57a4a', nu: true, cuoi: true, ao: 'vest', mau: '#f0938a', trong: '#fdf3e4', quan: '#f0e0c6', giay: '#f7f7f5', pk: ['kep'] },
  'quay-dung-video': { ten: 'Quay dựng video', toc: 'roi', mt: '#3a2a24', ao: 'hoodie', mau: '#34404f', trong: '#34404f', quan: '#2a2c33', giay: '#e07a5f', mu: ['nguoc', '#2b2d36'], pk: ['tai_nghe'], tn: '#15161b' },
  'thu-quy': { ten: 'Thủ quỹ', toc: 'bob', mt: '#8a5636', nu: true, cuoi: true, ao: 'vest', mau: '#27365c', trong: '#ffffff', quan: '#23262f', giay: '#3a2c28' },
  'tro-ly-ca-nhan': { ten: 'Trợ lý cá nhân', toc: 'ngan', mt: '#4a3228', cuoi: true, ao: 'len', mau: '#a6dccf', trong: '#d6f0e8', tay: '#ffffff', quan: '#2c3350', giay: '#2b2a30' },
  'tro-ly-dieu-hanh': { ten: 'Trợ lý điều hành', toc: 'dai', mt: '#8a5c42', nu: true, ao: 'vest', mau: '#b9a4d6', trong: '#fdf6ea', quan: '#6d7078', giay: '#e6dccf' },
  'tro-ly-tong-giam-doc': { ten: 'Trợ lý giám đốc', toc: 'bui', mt: '#4a3026', nu: true, ao: 'vest', mau: '#e7aeb4', trong: '#ffffff', quan: '#2c3658', giay: '#2b2f45', vay: true },
};
const MAC_DINH = 'hanh-chinh-van-phong';
export const lay = (ma?: string): Nv => KHO[ma && Object.hasOwn(KHO, ma) ? ma : MAC_DINH];

// ---------------------------------------------------------------- vật liệu
const ten_vl = ['da', 'da_dam', 'toc', 'may', 'ao', 'trong', 'vien', 'quan', 'giay', 'de', 'trang', 'mong', 'den', 'moi', 'luoi', 'ma', 'mu', 'kim', 'day', 'tay', 'cv', 'tn', 'kep', 'bac'] as const;
type Vl = Record<(typeof ten_vl)[number], THREE.MeshStandardMaterial>;
const toi_di = (c: string, k: number) => new THREE.Color(c).lerp(new THREE.Color('#000000'), k);
function vat_lieu(ma: string | undefined, mau_ai: string): Vl {
  const n = lay(ma), da = n.da ?? '#f9cda9';
  const s = (c: string | THREE.Color, r = 0.62) => new THREE.MeshStandardMaterial({ color: c, roughness: r, side: THREE.DoubleSide });
  const v: Vl = { da: s(da, 0.55), da_dam: s(new THREE.Color(da).lerp(new THREE.Color('#d9774f'), 0.35), 0.6), toc: s(n.mt, 0.42), may: s(toi_di(n.mt, 0.25), 0.6), ao: s(n.mau, 0.8), trong: s(n.trong ?? n.mau, 0.8), vien: s(toi_di(n.mau, 0.2), 0.8),
    quan: s(n.quan, 0.85), giay: s(n.giay, 0.5), de: s('#fbfaf6', 0.6), trang: s('#ffffff', 0.25), mong: s('#6b3d22', 0.25), den: s('#1d1413', 0.25), moi: s('#8c3a34', 0.7), luoi: s('#ee8f86', 0.6), ma: s('#ff9d8c', 0.9), mu: s(n.mu?.[1] ?? '#888888', 0.8), kim: s('#5a4032', 0.4), day: s(mau_ai, 0.6), tay: s(n.tay ?? (['gile', 'yem', 'hoodie'].includes(n.ao) ? n.trong! : n.mau), 0.8), cv: s(n.cv ?? '#000000', 0.6), tn: s(n.tn ?? toi_di(n.mt, 0.25), 0.4), kep: s(n.kep1 ?? '#7cc7e8', 0.4), bac: s('#a3a3a8', 0.5) };
  return v;
}
/** Một vật liệu cho cả người để vẽ cả người bằng một lệnh. Màu, độ nhám, chỗ nào là áo (sáng lên khi được chọn) nằm ở từng đỉnh, do gom() ghi. */
function vat_lieu_chung() {
  const v = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide });
  v.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 nham_ao; varying vec2 vNhamAo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvNhamAo = nham_ao;');
    // Character làm xám bằng cách hạ màu chung từ 1 xuống 0.85, đọc ngược lại để khử màu ở từng đỉnh.
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vNhamAo;')
      .replace('#include <color_fragment>', 'diffuseColor.rgb = mix(vColor.rgb, vec3(dot(vColor.rgb, vec3(0.3, 0.59, 0.11)) * 0.85), clamp((1.0 - diffuse.r) / 0.15, 0.0, 1.0));')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vNhamAo.x;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vNhamAo.y;');
  };
  return v;
}
export interface Bo { ma: string; vl: Vl; chung: THREE.MeshStandardMaterial }
/** Gắn vật liệu chung vào bộ có sẵn của Character để mờ dần và xám đi cùng lúc. */
export function them_vat_lieu<T extends { list: THREE.MeshStandardMaterial[]; base: THREE.Color[] }>(m: T, ma: string | undefined, mau_ai: string): T & { nv: Bo } {
  const chung = vat_lieu_chung();
  m.list.push(chung); m.base.push(chung.color.clone());
  return Object.assign(m, { nv: { ma: `${ma}|${mau_ai}`, vl: vat_lieu(ma, mau_ai), chung }, shirt: chung });
}

// ---------------------------------------------------------------- khối hình
const R = 0.26, rad = Math.PI / 180, V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const tron = (a: number, b: number, t: number) => a + (b - a) * t, muot = (t: number) => t * t * (3 - 2 * t);
/** Điểm trên đầu theo góc: ngang 0 là chính diện, đứng 90 là đỉnh. Dưới 0 thì thả thẳng xuống để làm tóc dài. */
const P = (ng: number, d: number, k: number) => {
  const c = d >= 0 ? Math.cos(d * rad) : Math.max(0.9, Math.cos(d * rad));
  return V(Math.sin(ng * rad) * c * R * k * 1.03, d >= 0 ? Math.sin(d * rad) * R * k * 0.97 : (d / 90) * R * 1.7, Math.cos(ng * rad) * c * R * k);
};
function luoi(hang: THREE.Vector3[][], kin = false): THREE.BufferGeometry {
  const c = hang[0].length, v: number[] = [], ix: number[] = [];
  hang.forEach((h) => h.forEach((p) => v.push(p.x, p.y, p.z)));
  for (let i = 0; i < hang.length - 1; i++) for (let j = 0; j < (kin ? c : c - 1); j++) { const a = i * c + j, b = i * c + ((j + 1) % c), d = a + c, e = b + c; ix.push(a, d, b, b, d, e); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
/** Một lọn: ống dẹt, thon về ngọn. */
function lon(ds: THREE.Vector3[], w: number, det = 0.5, goc = 0.55, tam = V(0, 0, 0), n = 12, deu = false) {
  const c = new THREE.CatmullRomCurve3(ds), hang: THREE.Vector3[][] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, p = c.getPoint(t), T = c.getTangent(t), N = p.clone().sub(tam).normalize(), B = V(0, 0, 0).crossVectors(T, N).normalize(); N.crossVectors(B, T).normalize();
    const r = w * (deu ? 1 : t < 0.35 ? tron(goc, 1, Math.sin((t / 0.35) * Math.PI / 2)) : Math.pow(Math.max(0.0004, 1 - ((t - 0.35) / 0.65) ** 2), 0.6));
    hang.push(Array.from({ length: 8 }, (_, k) => { const a = (k / 8) * Math.PI * 2; return p.clone().addScaledVector(B, Math.cos(a) * r).addScaledVector(N, Math.sin(a) * r * det); }));
  }
  return luoi(hang, true);
}
const lg = (ds: [number, number, number][], w: number, det?: number) => lon(ds.map(([a, b, k]) => P(a, b, k)), w, det);
/** Vỏ tóc ôm đầu, mép theo đường chân tóc, có rãnh chia lọn. */
function vo(chan: [number, number][], k = 1.1, ranh = 8, day = 0.028) {
  const N = 96, M = 16, min = (ng: number) => { const a = Math.abs(ng); let i = 0; while (i < chan.length - 2 && a > chan[i + 1][0]) i++; return tron(chan[i][1], chan[i + 1][1], muot(Math.min(1, Math.max(0, (a - chan[i][0]) / (chan[i + 1][0] - chan[i][0]))))); };
  const hang: THREE.Vector3[][] = [];
  for (let j = 0; j <= M + 1; j++) hang.push(Array.from({ length: N }, (_, i) => {
    const ng = -180 + (360 * i) / N, t = Math.min(1, j / M), m = min(ng), d = j > M ? m + 5 : 90 + (m - 90) * t;
    return P(ng, d, j > M ? 0.93 : k + day * Math.abs(Math.sin((ranh * ng * rad) / 2 + t * 0.9)) * Math.min(1, t * 1.8) + 0.02 * Math.sin(t * Math.PI));
  }));
  return luoi(hang, true);
}
const cau = (x: number, y: number, z: number, a: number, b = a, c = a) => { const g = new THREE.SphereGeometry(1, 20, 14); g.scale(a, b, c); g.translate(x, y, z); g.deleteAttribute('uv'); return g; };
const gop = (ds: THREE.BufferGeometry[]) => mergeGeometries(ds, false)!;

const NGAN: [number, number][] = [[0, 50], [44, 46], [64, 0], [78, 12], [104, 12], [120, -26], [180, -32]];
const DAI: [number, number][] = [[0, 52], [40, 48], [56, -20], [68, -40], [120, -44], [180, -46]];
const COT: [number, number][] = [[0, 50], [44, 46], [62, 8], [78, 14], [104, 14], [120, -20], [180, -26]];
/** Mái lệch: từ ngôi bên trái quét sang phải. */
const mai_lech = (dai = 0) => [
  lg([[30, 78, 1.1], [0, 66, 1.2], [-34, 44, 1.19], [-62, 12 - dai, 1.12]], 0.072), lg([[30, 76, 1.1], [6, 60, 1.21], [-20, 42, 1.2], [-44, 20, 1.12]], 0.07),
  lg([[30, 74, 1.1], [14, 58, 1.2], [-4, 42, 1.19], [-22, 27, 1.12]], 0.062), lg([[32, 72, 1.1], [24, 56, 1.18], [12, 42, 1.17], [0, 32, 1.11]], 0.05),
  lg([[32, 78, 1.1], [44, 60, 1.19], [56, 38, 1.18], [64, 8 - dai, 1.11]], 0.068), lg([[30, 74, 1.1], [36, 56, 1.18], [42, 42, 1.17], [46, 28, 1.11]], 0.05)];
const lon_ben = () => [-1, 1].flatMap((s) => [lg([[s * 62, 50, 1.1], [s * 66, 10, 1.12], [s * 63, -24, 1.08], [s * 52, -44, 0.96]], 0.052), lg([[s * 84, 50, 1.1], [s * 88, 0, 1.12], [s * 88, -28, 1.08], [s * 76, -50, 0.94]], 0.062)]);
const bui_toc = (x: number, y: number, z: number, r: number) => [cau(x, y, z, r), ...[0, 1, 2, 3].map((i) => { const a = i * 0.8; return lon([0, 1, 2, 3, 4].map((k) => { const b = a + k * 0.75; return V(x + Math.cos(b) * r * 0.82, y + (k - 2) * r * 0.38, z + Math.sin(b) * r * 0.82); }), r * 0.42, 0.6, 0.5, V(x, y, z)); })];
const TOC: Record<Toc, () => THREE.BufferGeometry> = {
  ngan: () => gop([vo(NGAN), ...mai_lech(), lg([[-10, 84, 1.12], [-60, 70, 1.22], [-110, 50, 1.2], [-140, 20, 1.1]], 0.07), lg([[150, 80, 1.1], [172, 92, 1.22], [200, 76, 1.34]], 0.026)]),
  roi: () => gop([vo(NGAN, 1.12, 10, 0.04), ...mai_lech(-6), ...[[-120, 66], [-70, 74], [-150, 44], [110, 66], [70, 72], [150, 44], [180, 58]].map(([a, d], i) => lg([[a, d, 1.08], [a + 10, d - 12, 1.24], [a + 18, d - 26 + (i % 3) * 4, 1.31]], 0.062)),
    lg([[20, 80, 1.1], [6, 88, 1.3], [-20, 80, 1.42]], 0.026), lg([[40, 78, 1.1], [60, 84, 1.26], [80, 74, 1.36]], 0.022)]),
  vuot: () => gop([vo([[0, 46], [40, 42], [62, 2], [78, 12], [104, 12], [120, -26], [180, -32]], 1.09, 9, 0.03), ...[-44, -30, -15, 0, 15, 30, 44].map((a, i) => lg([[a, 41, 1.03], [a * 0.96 + 6, 55, 1.2 - Math.abs(a) * 0.0012], [a * 1.1 + 16, 72, 1.24 - Math.abs(a) * 0.001], [a * 2 + 40, 78, 1.12]], 0.056 + (i % 2) * 0.006, 0.62))]),
  vuot_lech: () => gop([vo([[0, 46], [40, 42], [62, 2], [78, 12], [104, 12], [120, -26], [180, -32]], 1.09, 9, 0.03), ...[-46, -32, -18, -4, 10, 24, 38].map((a, i) => lg([[a, 41 - (i === 0 ? 6 : 0), 1.03], [a - 12, 55, 1.22 - i * 0.008], [a - 34, 70, 1.26 - i * 0.012], [a - 78, 74, 1.12]], 0.06, 0.62)), lg([[36, 44, 1.04], [48, 40, 1.12], [58, 24, 1.13], [62, 6, 1.06]], 0.05)]),
  dai: () => gop([vo(DAI, 1.09, 9, 0.022), ...mai_lech(4), ...[-1, 1].flatMap((s) => [lg([[s * 60, 50, 1.1], [s * 64, 6, 1.13], [s * 60, -34, 1.12], [s * 50, -74, 1.0]], 0.056), lg([[s * 86, 50, 1.1], [s * 90, 0, 1.13], [s * 88, -40, 1.12], [s * 80, -84, 1.0]], 0.075)]), ...[115, 145, 180, 215, 245].map((a) => lg([[a, 40, 1.08], [a, -10, 1.14], [a, -50, 1.14], [a, -88, 1.02]], 0.1))]),
  luon: () => gop([vo(DAI, 1.09, 9, 0.022), ...mai_lech(0), ...[-1, 1].flatMap((s) => [62, 84, 104].map((a, i) => lg([[s * a, 44, 1.1], [s * (a + 6), 8, 1.15], [s * (a - 5), -26, 1.13], [s * (a + 8), -58, 1.26], [s * (a - 4), -92 + i * 4, 1.16]], 0.078))), ...[130, 160, 200, 230].map((a) => lg([[a, 40, 1.08], [a + 6, 0, 1.15], [a - 6, -40, 1.14], [a + 6, -74, 1.28], [a, -100, 1.14]], 0.1))]),
  bui_thap: () => gop([vo([[0, 50], [44, 46], [62, 0], [80, -8], [104, -10], [120, -24], [180, -34]], 1.1, 10, 0.022), ...mai_lech(6), ...bui_toc(0.17, -0.19, -0.235, 0.105), lg([[-60, 40, 1.12], [-66, 4, 1.13], [-62, -34, 1.05]], 0.028)]),
  bob: () => gop([vo(DAI, 1.09, 9, 0.022), ...mai_lech(4), ...lon_ben()]),
  duoi_ngua: () => gop([vo(COT, 1.1, 10, 0.022), ...mai_lech(8), lg([[-60, 40, 1.12], [-66, 6, 1.14], [-64, -26, 1.12], [-60, -44, 1.06]], 0.03), lg([[62, 40, 1.12], [66, 6, 1.14], [64, -26, 1.12], [60, -44, 1.06]], 0.03),
    ...[[0, 0], [0.05, 0.02], [-0.05, -0.02], [0, 0.05]].map(([dx, dz]) => lon([V(-0.06, 0.2, -0.19), V(-0.16 + dx, 0.27, -0.31 + dz), V(-0.27 + dx * 1.4, 0.12, -0.36 + dz), V(-0.26 + dx, -0.08, -0.33 + dz), V(-0.18, -0.24, -0.29)], 0.074, 0.75, 0.5, V(-0.1, 0, -0.1)))]),
  bui: () => gop([vo(COT, 1.1, 10, 0.022), ...mai_lech(10), ...bui_toc(0, 0.335, -0.06, 0.115), lg([[-60, 36, 1.12], [-66, 0, 1.13], [-60, -40, 1.05]], 0.026), lg([[62, 36, 1.12], [66, 0, 1.13], [60, -40, 1.05]], 0.026)]),
  hai_bui: () => gop([vo(COT, 1.1, 10, 0.022), ...[-36, -18, 0, 18, 36].map((a) => lg([[a * 0.4, 80, 1.1], [a * 0.8, 60, 1.2], [a, 42, 1.18], [a * 1.06, 24 - Math.abs(a) * 0.12, 1.11]], 0.056)), ...bui_toc(-0.21, 0.24, -0.02, 0.095), ...bui_toc(0.21, 0.24, -0.02, 0.095), lg([[-56, 40, 1.12], [-64, 4, 1.14], [-58, -44, 1.05]], 0.034), lg([[56, 40, 1.12], [64, 4, 1.14], [58, -44, 1.05]], 0.034)]),
};

/** Mảng vải ôm thân theo mặt cắt [bán kính, cao], hở phía trước một góc thay đổi theo chiều cao. */
const cat = (mc: [number, number][], v: number): [number, number] => { const x = v * (mc.length - 1), i = Math.min(mc.length - 2, Math.floor(x)), t = muot(x - i) * 0.5 + (x - i) * 0.5; return [tron(mc[i][0], mc[i + 1][0], t), tron(mc[i][1], mc[i + 1][1], t)]; };
const DAY = 0.87, dt = (r: number, y: number, a: number) => V(Math.sin(a * rad) * r, y, Math.cos(a * rad) * r * DAY);
const mang = (mc: [number, number][], tu: (v: number) => number, den: (v: number) => number, M = 12, N = 32) => luoi(Array.from({ length: M + 1 }, (_, j) => { const v = j / M, [r, y] = cat(mc, v); return Array.from({ length: N + 1 }, (_, i) => dt(r, y, tron(tu(v), den(v), i / N))); }));
const THAN: [number, number][] = [[0.202, -0.01], [0.202, 0.1], [0.194, 0.22], [0.186, 0.34], [0.176, 0.44], [0.134, 0.52], [0.075, 0.57]];
const NGOAI: [number, number][] = [[0.222, -0.02], [0.217, 0.08], [0.21, 0.2], [0.205, 0.32], [0.19, 0.44], [0.15, 0.53], [0.1, 0.585]];
const HONG: [number, number][] = [[0.02, -0.06], [0.13, -0.055], [0.178, -0.01], [0.185, 0.06]];
const ho = (d: number, t: number, c = 0.42) => (v: number) => (v < c ? d : tron(d, t, muot((v - c) / (1 - c))));
const ao_ngoai = (d: number, t: number, c?: number) => { const h = ho(d, t, c); return mang(NGOAI, h, (v) => 360 - h(v)); };
const ve_ao = (d: number, t: number, w: number, tu = 0.4, c?: number) => { const h = ho(d, t, c); return gop([-1, 1].map((s) => lon(Array.from({ length: 7 }, (_, i) => { const v = tron(tu, 0.99, i / 6), [r, y] = cat(NGOAI, v); return dt(r + 0.008, y, s * (h(v) + w * 90 * Math.sin((i / 6) * Math.PI) * 1.2)); }), w, 0.28, 0.2, V(0, 0.2, 0), 18))); };
const vong = (r: number, o: number, y: number, a = 0) => { const g = new THREE.TorusGeometry(r, o, 10, 32); g.rotateX(Math.PI / 2 + a); g.scale(1, 1, DAY); g.translate(0, y, 0); g.deleteAttribute('uv'); return g; };
const co_ao = () => gop([-1, 1].map((s) => { const g = new THREE.BoxGeometry(0.085, 0.045, 0.014); g.deleteAttribute('uv'); g.rotateZ(s * -0.55); g.rotateX(-0.35); g.rotateY(s * 0.35); g.translate(s * 0.05, 0.545, 0.105); return g; }));
const cung = (r: number, o: number, goc: number, len = 1) => { const g = new THREE.TorusGeometry(r, o, 8, 20, goc); g.rotateZ(len > 0 ? Math.PI / 2 - goc / 2 : -Math.PI / 2 - goc / 2); return g; };

const KHUYU = -0.14, GOI = -0.18; // chỗ gập, tính từ vai và từ hông; hình nộm bai-nhay/khop.py dùng cùng số
function dung() {
  const dau = new THREE.SphereGeometry(R, 32, 24), p = dau.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / R, m = y < 0.15 ? Math.sin(Math.min(1, (0.15 - y) / 1.15) * Math.PI) : 0; p.setXYZ(i, p.getX(i) * (1.02 + 0.075 * m), p.getY(i) * 0.94, p.getZ(i) * (0.985 + 0.03 * m)); }
  dau.computeVertexNormals();
  // Ống nối hai khớp ở độ cao tu và den; hai ống chung một đầu tròn nên gập vẫn liền.
  const ong = (r: number, tu: number, den: number) => { const g = new THREE.CapsuleGeometry(r, tu - den, 6, 14); g.translate(0, (tu + den) / 2, 0); return g; };
  const mieng = new THREE.CircleGeometry(0.043, 24, Math.PI, Math.PI); mieng.scale(1, 0.95, 1);
  return {
    dau, tay1: ong(0.056, -0.045, KHUYU), tay2: ong(0.056, 0, -0.195 - KHUYU), chan1: ong(0.075, -0.055, GOI), chan2: ong(0.075, 0, -0.225 - GOI), mieng, luoi_mieng: (() => { const g = new THREE.CircleGeometry(0.024, 18); g.scale(1, 0.62, 1); return g; })(),
    cau: new THREE.SphereGeometry(1, 14, 10), hop: new THREE.BoxGeometry(1, 1, 1), cuoi: cung(0.04, 0.0062, 1.75, -1), mi: cung(0.054, 0.0075, 2.5), may: cung(0.075, 0.0105, 0.95), may_nu: cung(0.078, 0.0072, 0.9),
    gong: new THREE.TorusGeometry(0.076, 0.0085, 6, 24), cau_kinh: cung(0.03, 0.007, 2.0), chop: new THREE.ConeGeometry(0.006, 0.026, 6),
    than: mang(THAN, () => 0, () => 360), hong: mang(HONG, () => 0, () => 360), co: new THREE.CylinderGeometry(0.062, 0.07, 0.1, 18),
    vest: ao_ngoai(0, 40), ve_vest: ve_ao(0, 40, 0.034), khoac: ao_ngoai(15, 34, 0.2), vien_khoac: ve_ao(15, 34, 0.017, 0.02, 0.2), gile: ao_ngoai(12, 38, 0.3), vien_gile: ve_ao(12, 38, 0.015, 0.02, 0.3),
    co_ao: co_ao(), gau: vong(0.196, 0.018, 0.0), co_len: vong(0.082, 0.024, 0.555), mu_trum: gop([vong(0.125, 0.052, 0.53, -0.28), cau(0, 0.5, -0.13, 0.13, 0.09, 0.07)]),
    tui: mang([[0.207, 0.08], [0.207, 0.14], [0.2, 0.2]], (v) => tron(-42, -26, v), (v) => tron(42, 26, v), 8, 20), day_mu: gop([-1, 1].map((s) => lon([V(s * 0.045, 0.52, 0.15), V(s * 0.05, 0.45, 0.17), V(s * 0.048, 0.37, 0.178)], 0.0085, 1, 1, V(0, 0.4, 0), 10, true))),
    yem: mang([[0.21, 0.02], [0.206, 0.14], [0.2, 0.26], [0.193, 0.38]], (v) => tron(-52, -34, v), (v) => tron(52, 34, v), 12, 24), vay: mang([[0.262, -0.13], [0.24, -0.04], [0.214, 0.06], [0.206, 0.14]], () => 0, () => 360),
    quai: gop([-1, 1].map((s) => lon([V(s * 0.1, 0.36, 0.148), V(s * 0.115, 0.47, 0.115), V(s * 0.115, 0.52, 0.0), V(s * 0.09, 0.4, -0.15), V(s * 0.05, 0.14, -0.19)], 0.024, 0.3, 1, V(0, 0.3, 0), 18, true))),
    soc: vong(0.189, 0.016, 0.27), day_the: gop([-1, 1].map((s) => lon([V(s * 0.09, 0.565, -0.03), V(s * 0.085, 0.53, 0.105), V(s * 0.05, 0.41, 0.196), V(0, 0.285, 0.206)], 0.009, 0.4, 1, V(0, 0.3, 0), 16, true))),
    ca_vat: (() => { const g = lon([V(0, 0.53, 0.115), V(0, 0.44, 0.172), V(0, 0.3, 0.188), V(0, 0.2, 0.19)], 0.026, 0.3, 0.6, V(0, 0.3, 0)); return g; })(),
    be_re: gop([(() => { const g = cau(0, 0, 0, 0.325, 0.115, 0.31); g.rotateZ(0.2); g.rotateX(-0.12); g.translate(-0.02, 0.225, -0.03); return g; })(), (() => { const g = vong(0.262, 0.022, 0, 0); g.rotateZ(0.1); g.translate(0, 0.155, -0.005); return g; })(), cau(-0.045, 0.35, -0.03, 0.013, 0.03, 0.013)]),
    luoi_trai: gop([vo([[0, 30], [90, 18], [180, 4]], 1.25, 0, 0), (() => { const g = cau(0, 0, 0, 0.21, 0.017, 0.2); g.rotateX(0.16); g.translate(0, 0.15, 0.31); return g; })(), cau(0, 0.318, 0, 0.022, 0.012, 0.022)]),
    nguoc: gop([vo([[0, 40], [50, 34], [90, 16], [180, 8]], 1.25, 0, 0), (() => { const g = cau(0, 0, 0, 0.2, 0.017, 0.19); g.rotateX(-0.2); g.translate(0, 0.045, -0.36); return g; })(), cau(0, 0.318, 0, 0.022, 0.012, 0.022)]),
    kep1: gop([lon([V(0.13, 0.215, 0.215), V(0.185, 0.175, 0.215), V(0.225, 0.12, 0.2)], 0.018, 0.6, 1, V(0, 0, 0), 8, true), lon([V(0.165, 0.235, 0.18), V(0.22, 0.19, 0.18), V(0.255, 0.135, 0.165)], 0.013, 0.6, 1, V(0, 0, 0), 8, true)]),
    bac: gop([-1, 1].flatMap((s) => [66, 76].map((a) => lg([[s * a, 34, 1.06], [s * (a + 3), 20, 1.09], [s * (a + 4), 8, 1.03]], 0.034, 0.35)))),
    tai_nghe: gop([lon([V(0.31, 0.0, 0), V(0.29, 0.15, 0), V(0.17, 0.27, 0), V(0, 0.315, 0), V(-0.17, 0.27, 0), V(-0.29, 0.15, 0), V(-0.31, 0, 0)], 0.021, 0.6, 1, V(0, 0, 0), 32, true), cau(0.305, -0.02, 0, 0.04, 0.078, 0.07), cau(-0.305, -0.02, 0, 0.04, 0.078, 0.07), lon([V(0.32, -0.06, 0.03), V(0.29, -0.15, 0.15), V(0.17, -0.165, 0.245)], 0.009, 1, 1, V(0, 0, 0), 14, true)]),
    tai_nghe_co: gop([(() => { const g = new THREE.TorusGeometry(0.135, 0.02, 10, 30, Math.PI * 1.25); g.rotateZ(Math.PI / 2 - Math.PI * 0.625); g.rotateX(-Math.PI / 2 - 0.12); g.translate(0, 0.575, -0.01); g.deleteAttribute('uv'); return g; })(), cau(0.13, 0.54, 0.085, 0.045, 0.055, 0.035), cau(-0.13, 0.54, 0.085, 0.045, 0.055, 0.035)]),
    gong_tay: gop([-1, 1].map((s) => lon([V(s * 0.17, 0.0, 0.215), V(s * 0.25, 0.0, 0.12), V(s * 0.275, 0.01, 0.0)], 0.0075, 1, 1, V(0, 0, 0), 10, true))),
  };
}
let kho_khoi: ReturnType<typeof dung> | null = null; const K = () => (kho_khoi ??= dung());
const kho_toc = new Map<Toc, THREE.BufferGeometry>(); const toc = (k: Toc) => { let g = kho_toc.get(k); if (!g) kho_toc.set(k, (g = TOC[k]())); return g; };

// ---------------------------------------------------------------- gộp khối
/** Đi qua cây JSX của một phần thân (chỉ có group, mesh và hàm không dùng hook), trả về các khối đã đặt đúng chỗ, có màu ở từng đỉnh. */
function gom(nut: ReactNode, ao: THREE.Material, goc = new THREE.Matrix4(), ra: THREE.BufferGeometry[] = []) {
  if (Array.isArray(nut)) nut.forEach((x) => gom(x, ao, goc, ra));
  else if (isValidElement<any>(nut)) {
    const p = nut.props;
    if (typeof nut.type === 'function') return gom((nut.type as (p: any) => ReactNode)(p), ao, goc, ra);
    const o = new THREE.Object3D();
    if (p.position) o.position.set(...(p.position as [number, number, number]));
    if (p.rotation) o.rotation.set(...(p.rotation as [number, number, number]));
    if (p.scale !== undefined) typeof p.scale === 'number' ? o.scale.setScalar(p.scale) : o.scale.set(...(p.scale as [number, number, number]));
    o.updateMatrix(); const mt = goc.clone().multiply(o.matrix);
    if (nut.type === 'mesh') {
      const g: THREE.BufferGeometry = p.geometry.clone().applyMatrix4(mt), v: THREE.MeshStandardMaterial = p.material, n = g.attributes.position.count, mau = v.color.toArray();
      g.deleteAttribute('uv');
      g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).map((_, i) => mau[i % 3]), 3));
      g.setAttribute('nham_ao', new THREE.BufferAttribute(new Float32Array(n * 2).map((_, i) => (i % 2 ? +(v === ao) : v.roughness)), 2));
      ra.push(g);
    }
    gom(p.children, ao, mt, ra);
  }
  return ra;
}
// ---------------------------------------------------------------- các phần thân, gắn vào khớp có sẵn
interface Phan { nv?: string; m: Vl }
const KhoiMat = ({ ben, m, nu }: { ben: 1 | -1; m: Vl; nu?: boolean }) => <>
    <mesh geometry={K().cau} material={m.trang} scale={[0.053, 0.064, 0.014]} />
    <mesh geometry={K().cau} material={m.mong} position={[-ben * 0.004, -0.002, 0.005]} scale={[0.043, 0.055, 0.014]} />
    <mesh geometry={K().cau} material={m.den} position={[-ben * 0.004, 0.001, 0.009]} scale={[0.028, 0.038, 0.0135]} />
    <mesh geometry={K().cau} material={m.trang} position={[0.012, 0.024, 0.02]} scale={[0.0145, 0.0175, 0.006]} />
    <mesh geometry={K().cau} material={m.trang} position={[-0.014, -0.022, 0.019]} scale={0.0065} />
    <mesh geometry={K().mi} material={m.may} position={[0, 0.006, 0.006]} scale={[1, 1.14, 1]} />
    {nu && <mesh geometry={K().chop} material={m.may} position={[ben * 0.058, 0.03, 0.002]} rotation={[0, 0, -ben * 1.05]} />}
  </>;

function KhoiDau({ nv, m }: Phan) {
  const n = lay(nv), k = K(), pk = n.pk ?? [];
  return <>
    <mesh geometry={k.co} material={m.da} position={[0, -0.255, 0]} />
    <mesh geometry={k.dau} material={m.da} />
    {[-1, 1].map((s) => <mesh key={s} geometry={k.cau} material={m.da} position={[s * 0.27, -0.02, 0.0]} scale={[0.036, 0.055, 0.04]} />)}
    {[-1, 1].map((s) => <group key={s} rotation={[0, s * 22 * rad, 0]}><group rotation={[-19 * rad, 0, 0]}><mesh geometry={n.nu ? k.may_nu : k.may} material={m.may} position={[0, -0.07, R * 0.995]} rotation={[0, 0, s * -0.1]} /></group></group>)}
    {[-1, 1].map((s) => <group key={s} rotation={[0, s * 44 * rad, 0]}><mesh geometry={k.cau} material={m.ma} position={[0, -0.085, R * 0.99]} scale={[0.036, 0.022, 0.006]} /></group>)}
    <mesh geometry={k.cau} material={m.da_dam} position={[0, -0.062, R * 1.0]} scale={[0.017, 0.012, 0.012]} />
    {n.cuoi ? <group position={[0, -0.1, R * 0.958]} rotation={[0.42, 0, 0]}><mesh geometry={k.mieng} material={m.moi} position={[0, 0, 0.012]} /><mesh geometry={k.luoi_mieng} material={m.luoi} position={[0, -0.026, 0.0135]} /></group>
      : <mesh geometry={k.cuoi} material={m.moi} position={[0, -0.085, R * 0.965]} rotation={[0.35, 0, 0]} />}
    <mesh geometry={toc(n.toc)} material={m.toc} scale={n.mu && n.mu[0] !== 'be_re' ? 0.92 : 1} />
    {n.toc === 'duoi_ngua' && <mesh geometry={k.cau} material={m.vien} position={[-0.115, 0.255, -0.235]} scale={[0.055, 0.055, 0.055]} />}
    {n.mu && <mesh geometry={k[n.mu[0]]} material={m.mu} />}
    {pk.includes('kinh') && <group>{[-1, 1].map((s) => <mesh key={s} geometry={k.gong} material={m.kim} position={[s * 0.099, -0.008, 0.262]} rotation={[0, s * 0.3, 0]} />)}<mesh geometry={k.cau_kinh} material={m.kim} position={[0, -0.012, 0.272]} /><mesh geometry={k.gong_tay} material={m.kim} /></group>}
    {pk.includes('tai_nghe') && <mesh geometry={k.tai_nghe} material={m.tn} scale={n.mu ? 1.08 : 1} />}
    {n.kep1 && <mesh geometry={k.kep1} material={m.kep} />}
    {pk.includes('bac') && <mesh geometry={k.bac} material={m.bac} />}
    {pk.includes('kep') && [[-0.19, 0.12, 0.22, '#f08aa5'], [-0.155, 0.175, 0.225, '#7cc7e8'], [0.19, 0.13, 0.215, '#f6c945']].map(([x, y, z], i) => <mesh key={i} geometry={k.cau} material={i === 1 ? m.day : m.ma} position={[x as number, y as number, z as number]} scale={[0.026, 0.026, 0.014]} />)}
  </>;
}
function KhoiThan({ nv, m }: Phan) {
  const n = lay(nv), k = K(), a = n.ao, ngoai = a === 'vest' || a === 'khoac' || a === 'gile';
  return <>
    <mesh geometry={k.hong} material={m.quan} />
    <mesh geometry={k.than} material={ngoai || a === 'yem' ? m.trong : m.ao} />
    {ngoai && <><mesh geometry={k[a]} material={m.ao} /><mesh geometry={a === 'vest' ? k.ve_vest : a === 'khoac' ? k.vien_khoac : k.vien_gile} material={m.vien} /></>}
    {(a === 'so_mi' || a === 'vest' || a === 'gile' || n.tay === '#ffffff') && <mesh geometry={k.co_ao} material={a === 'so_mi' ? m.ao : a === 'len' ? m.tay : m.trong} />}
    {a === 'so_mi' && [0.44, 0.35, 0.26, 0.17].map((y) => <mesh key={y} geometry={k.cau} material={m.trang} position={[0, y, 0.166 + (0.44 - y) * 0.02]} scale={0.0095} />)}
    {a === 'vest' && <mesh geometry={k.cau} material={m.vien} position={[0.02, 0.19, 0.188]} scale={0.013} />}
    {a === 'len' && <><mesh geometry={k.gau} material={m.trong} /><mesh geometry={k.co_len} material={m.trong} /><mesh geometry={k.soc} material={m.trong} /></>}
    {a === 'khoac' && <mesh geometry={k.co_len} material={m.trong} />}
    {a === 'hoodie' && <><mesh geometry={k.mu_trum} material={m.ao} /><mesh geometry={k.tui} material={m.vien} /><mesh geometry={k.day_mu} material={m.trong} /><mesh geometry={k.gau} material={m.vien} /></>}
    {a === 'yem' && <><mesh geometry={k.yem} material={m.ao} /><mesh geometry={k.vay} material={m.ao} /><mesh geometry={k.quai} material={m.vien} /><mesh geometry={k.co_ao} material={m.trong} /></>}
    {n.cv && <mesh geometry={k.ca_vat} material={m.cv} />}
    {n.vay && <mesh geometry={k.vay} material={m.quan} />}
    {n.pk?.includes('tai_nghe_co') && <mesh geometry={k.tai_nghe_co} material={m.de} />}
    {/* dây đeo thẻ mang màu của AI, để vẫn biết ai dùng Claude, Codex… */}
    <mesh geometry={k.day_the} material={m.day} /><mesh geometry={k.hop} material={m.trang} position={[0, 0.245, 0.212]} scale={[0.066, 0.082, 0.01]} /><mesh geometry={k.hop} material={m.day} position={[0, 0.268, 0.2165]} scale={[0.05, 0.016, 0.004]} />
  </>;
}

const KhoiTay1 = ({ m }: Phan) => <mesh geometry={K().tay1} material={m.tay} />;
function KhoiTay2({ nv, m }: Phan) {
  const a = lay(nv).ao;
  return <><mesh geometry={K().tay2} material={m.tay} /><mesh geometry={K().cau} material={a === 'so_mi' ? m.trang : a === 'len' ? m.trong : a === 'hoodie' ? m.ao : m.vien} position={[0, -0.236 - KHUYU, 0]} scale={[0.0595, 0.02, 0.0595]} /><mesh geometry={K().cau} material={m.da} position={[0, -0.292 - KHUYU, 0.004]} scale={[0.052, 0.058, 0.052]} /></>;
}
const KhoiChan1 = ({ nv, m }: Phan) => <mesh geometry={K().chan1} material={vai_chan(nv, m)} />;
const vai_chan = (nv: string | undefined, m: Vl) => (lay(nv).ao === 'yem' ? m.de : lay(nv).vay ? m.da : m.quan);
const KhoiChan2 = ({ nv, m }: Phan) => <>
  <mesh geometry={K().chan2} material={vai_chan(nv, m)} />
  <mesh geometry={K().cau} material={m.giay} position={[0, -0.325 - GOI, 0.035]} scale={[0.082, 0.062, 0.122]} />
  <mesh geometry={K().cau} material={m.de} position={[0, -0.366 - GOI, 0.037]} scale={[0.084, 0.024, 0.126]} />
</>;

// ---------------------------------------------------------------- khớp và khối liền
type Khop = RefObject<THREE.Group | null>;
/** Các khớp thêm vào cây có sẵn của Character. Không vẽ gì, chỉ để khối liền bám theo. children của Tay: đồ cầm tay, vị trí tính từ vai. */
export const Tay = ({ khop, children }: { khop: Khop; children?: ReactNode }) => <group ref={khop} position={[0, KHUYU, 0]}><group position={[0, -KHUYU, 0]}>{children}</group></group>;
export const Chan = ({ khop }: { khop: Khop }) => <group ref={khop} position={[0, GOI, 0]} />;
const DAU = { position: [0, 0.315, 0] as [number, number, number], scale: 1.24 };
export const Mat = ({ L, R: phai }: { L: Khop; R: Khop }) => <group {...DAU}>{([[1, L], [-1, phai]] as const).map(([ben, khop]) =>
  <group key={ben} rotation={[0, ben * 21.5 * rad, 0]}><group rotation={[4 * rad, 0, 0]}><group ref={khop} position={[0, 0, R * 0.985]} /></group></group>)}</group>;

/** Khớp nào mang khối nào. */
const PHAN = {
  torso: KhoiThan, head: (p: Phan) => <group {...DAU}><KhoiDau {...p} /></group>, eyeL: (p: Phan) => <KhoiMat ben={1} m={p.m} nu={lay(p.nv).nu} />, eyeR: (p: Phan) => <KhoiMat ben={-1} m={p.m} nu={lay(p.nv).nu} />,
  armL: KhoiTay1, khuyuL: KhoiTay2, armR: KhoiTay1, khuyuR: KhoiTay2, legL: KhoiChan1, goiL: KhoiChan2, legR: KhoiChan1, goiR: KhoiChan2,
};
const TEN_KHOP = Object.keys(PHAN) as (keyof typeof PHAN)[];
const kho_nguoi = new Map<string, THREE.BufferGeometry>();
/** Cả người thành một khối, mỗi đỉnh nhớ nó thuộc khớp nào. shortcut: không dọn, tối đa 42 nhân vật x 4 màu; cho tự chọn màu thì phải dọn. */
function khoi_nguoi(nv: string | undefined, m: Bo) {
  let g = kho_nguoi.get(m.ma);
  if (!g) kho_nguoi.set(m.ma, (g = gop(TEN_KHOP.flatMap((ten, i) => gom(PHAN[ten]({ nv, m: m.vl }), m.vl.ao).map((k) => {
    const n = k.attributes.position.count;
    k.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(n * 4).map((_, j) => (j % 4 ? 0 : i)), 4));
    k.setAttribute('skinWeight', new THREE.BufferAttribute(new Uint8Array(n * 4).map((_, j) => (j % 4 ? 0 : 255)), 4, true));
    return k;
  })))));
  return g;
}
/** Đặt sau các khớp trong cây, vì lúc nối xương thì khớp phải có rồi. */
export function Nguoi({ nv, m, bong, rig }: { nv?: string; m: Bo; bong: boolean; rig: Record<keyof typeof PHAN, Khop> }) {
  const luoi = useRef<THREE.SkinnedMesh>(null), khoi = useMemo(() => khoi_nguoi(nv, m), [nv, m]);
  useLayoutEffect(() => {
    const xuong = new THREE.Skeleton(TEN_KHOP.map((t) => rig[t].current as unknown as THREE.Bone), TEN_KHOP.map(() => new THREE.Matrix4()));
    luoi.current!.bind(xuong, new THREE.Matrix4());
    luoi.current!.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.8, 0), 1.3); // khỏi tính lại theo từng dáng
    return () => xuong.dispose();
  }, [rig]);
  return <skinnedMesh ref={luoi} geometry={khoi} material={m.chung} castShadow={bong} />;
}
