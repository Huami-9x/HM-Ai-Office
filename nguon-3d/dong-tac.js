// Diễn các bài trong bai-nhay.json (làm bằng hình nộm Blender, xem bai-nhay/): lần lượt hết bài này tới bài khác, cứ hai điệu nhảy lại một lượt thể dục.
import BO from './bai-nhay.json' with { type: 'json' };

const HONG = 0.4; // độ cao của hông, HIP_Y trong geometry.ts
const NHAY = Object.keys(BO.bai).filter((t) => t !== 'the_duc').flatMap((t, i) => (i % 2 ? [t] : ['the_duc', t])).map((ten) => ({ ten, lau: BO.bai[ten].dai * Math.ceil(18 / BO.bai[ten].dai) }));
const HET_LUOT = NHAY.reduce((a, b) => a + b.lau, 0);

/** Dáng d với các quaternion đổi dấu cho cùng chiều dáng moc (q và -q là một góc, nội suy giữa hai dấu thì giật). */
const cung_chieu = (d, moc) => d.map((x, j) => { const g = j - ((j - 3) % 4); return j > 2 && d[g] * moc[g] + d[g + 1] * moc[g + 1] + d[g + 2] * moc[g + 2] + d[g + 3] * moc[g + 3] < 0 ? -x : x; });
for (const b of Object.values(BO.bai)) { const d = b.dang, dau = cung_chieu(d[0], d.at(-1)); b.vong = [cung_chieu(d.at(-1), d[0]), ...d, dau, cung_chieu(d[1], dau)]; }

/** Dáng ở giây t, nội suy bậc ba qua bốn dáng gần nhất cho mượt: [dời thân x y z, rồi x y z w của từng khớp theo BO.khop]. */
export function dang_luc(ten, t, ra = []) {
  const { dai, dang, vong } = BO.bai[ten], n = dang.length, f = ((t % dai) / dai) * n, i = Math.min(Math.floor(f), n - 1), k = f - i;
  const [a, b, c, d] = vong.slice(i, i + 4);
  for (let j = 0; j < b.length; j++) ra[j] = (b[j] + 0.5 * k * (c[j] - a[j] + k * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + k * (3 * (b[j] - c[j]) + d[j] - a[j])))) / 1000;
  for (let j = 3; j < ra.length; j += 4) { const l = Math.hypot(ra[j], ra[j + 1], ra[j + 2], ra[j + 3]); for (let m = 0; m < 4; m++) ra[j + m] /= l; }
  return ra;
}
/** Bài đang tới lượt, giây trong bài và số giây còn lại; ai cũng tính từ một đồng hồ nên cả nhóm nhảy đều nhau. */
export function bai_nhay_luc(t) {
  t %= HET_LUOT;
  for (const b of NHAY) { if (t < b.lau) return [b.ten, t, b.lau - t]; t -= b.lau; }
  return [NHAY[0].ten, 0, 0];
}

const D = [];
/** Kéo các khớp về dáng của bài, w từ 0 (giữ dáng đang có) tới 1. Đầu và cuối bài về dáng đứng để sang bài khác không giật. */
export function dien(rig, t, w) {
  const [ten, luc, con] = bai_nhay_luc(t), than = rig.body.current;
  w *= Math.min(1, luc / 0.4, con / 0.4);
  if (w <= 0) return;
  dang_luc(ten, luc, D);
  const khop = { than, dau: rig.head.current, 'tay_tren.L': rig.armL.current, 'tay_duoi.L': rig.khuyuL.current, 'tay_tren.R': rig.armR.current, 'tay_duoi.R': rig.khuyuR.current,
    'dui.L': rig.legL.current, 'cang.L': rig.goiL.current, 'dui.R': rig.legR.current, 'cang.R': rig.goiR.current };
  BO.khop.forEach((k, i) => { const o = khop[k]; if (o) o.quaternion.slerp(o.quaternion.clone().fromArray(D, 3 + i * 4), w); });
  // Nhân vật xoay quanh bàn chân, hình nộm xoay quanh hông: dời thân bù lại.
  const q = than.quaternion.clone().fromArray(D, 3), hong = than.position.clone().set(0, HONG, 0).applyQuaternion(q);
  than.position.lerp(hong.set(D[0] - hong.x, D[1] + HONG - hong.y, D[2] - hong.z), w);
}
