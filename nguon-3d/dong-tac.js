// Diễn các bài trong bai-nhay.json (làm bằng hình nộm Blender, xem bai-nhay/): bài the_duc cho người tập, các bài còn lại là bài nhảy, lần lượt hết bài này tới bài khác.
import BO from './bai-nhay.json' with { type: 'json' };

const HONG = 0.4; // độ cao của hông, HIP_Y trong geometry.ts
const NHAY = Object.keys(BO.bai).filter((t) => t !== 'the_duc').map((ten) => ({ ten, lau: BO.bai[ten].dai * Math.ceil(18 / BO.bai[ten].dai) }));
const HET_LUOT = NHAY.reduce((a, b) => a + b.lau, 0);

/** Dáng ở giây t, nội suy bậc ba qua bốn dáng gần nhất cho mượt: [dời thân x y z, rồi x y z w của từng khớp theo BO.khop]. */
export function dang_luc(ten, t, ra = []) {
  const { dai, dang } = BO.bai[ten], n = dang.length, f = ((t % dai) / dai) * n, i = Math.floor(f), k = f - i;
  const [a, b, c, d] = [-1, 0, 1, 2].map((j) => dang[(i + j + n) % n]);
  for (let j = 0; j < b.length; j++) ra[j] = (b[j] + 0.5 * k * (c[j] - a[j] + k * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + k * (3 * (b[j] - c[j]) + d[j] - a[j])))) / 1000;
  for (let j = 3; j < ra.length; j += 4) { const l = Math.hypot(ra[j], ra[j + 1], ra[j + 2], ra[j + 3]); for (let m = 0; m < 4; m++) ra[j + m] /= l; }
  return ra;
}
/** Bài nhảy đang tới lượt và giây trong bài; ai cũng tính từ một đồng hồ nên cả nhóm nhảy đều nhau. */
export function bai_nhay_luc(t) {
  t %= HET_LUOT;
  for (const b of NHAY) { if (t < b.lau) return [b.ten, t]; t -= b.lau; }
  return [NHAY[0].ten, 0];
}

const D = [];
/** Kéo các khớp về dáng của bài, w từ 0 (giữ dáng đang có) tới 1. */
export function dien(rig, viec, t, w) {
  if (w <= 0) return;
  const [ten, luc] = viec === 'nhay' ? bai_nhay_luc(t) : ['the_duc', t], than = rig.body.current;
  dang_luc(ten, luc, D);
  const khop = { than, dau: rig.head.current, 'tay_tren.L': rig.armL.current, 'tay_duoi.L': rig.khuyuL.current, 'tay_tren.R': rig.armR.current, 'tay_duoi.R': rig.khuyuR.current,
    'dui.L': rig.legL.current, 'cang.L': rig.goiL.current, 'dui.R': rig.legR.current, 'cang.R': rig.goiR.current };
  BO.khop.forEach((k, i) => { const o = khop[k]; if (o) o.quaternion.slerp(o.quaternion.clone().fromArray(D, 3 + i * 4), w); });
  // Nhân vật xoay quanh bàn chân, hình nộm xoay quanh hông: dời thân bù lại.
  const q = than.quaternion.clone().fromArray(D, 3), hong = than.position.clone().set(0, HONG, 0).applyQuaternion(q);
  than.position.lerp(hong.set(D[0] - hong.x, D[1] + HONG - hong.y, D[2] - hong.z), w);
}
