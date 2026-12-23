// Đặt nhãn tên lên màn hình mỗi khung hình, thay phần xếp nhãn của repo gốc. Chỗ nằm do cho-nhan.js chọn.
import * as THREE from 'three';
import type { LabelEntry } from '../src/office/characters/labelLayout.ts';
import { tim_cho } from './cho-nhan.js';
import { damp } from '../src/office/util/random.ts';

type Nhan = LabelEntry & { tt: () => string; dau?: THREE.Object3D; cao?: number; hy: number; r: number; goc: number; dx: number; tx: number; ty: number };
const CO_HUY = ['waiting', 'error', 'done', 'unknown'];  // trạng thái có dấu nổi trên đầu, nhãn phải nằm trên dấu đó
const c = new THREE.Vector3(), t = new THREE.Vector3();

export function xep(ds: LabelEntry[], camera: THREE.Camera, cao: number, ti_le: number, dt: number) {
  const ds_nhan = (ds as Nhan[]).filter((e) => e.visible && (e.dau ??= e.anchor.parent!.getObjectByName('head:' + e.key)));
  for (const e of ds_nhan) {
    c.set(0, 0.315, 0).applyMatrix4(e.dau!.matrixWorld); t.setFromMatrixPosition(e.anchor.matrixWorld);
    // Lấy độ cao thật của đầu nhưng làm mượt, để nhãn không nhún theo từng bước chân.
    e.cao = e.cao === undefined ? c.y - t.y : damp(e.cao, c.y - t.y, 5, dt);
    const y = t.y + e.cao, x = t.x, z = t.z, px = () => (-t.y * 0.5 + 0.5) * cao;
    t.set(x, y, z).project(camera); e.hy = px();
    t.set(x, y + 0.32 * e.dau!.matrixWorld.getMaxScaleOnAxis(), z).project(camera); e.r = Math.max(1, e.hy - px());
    e.goc = e.hy - e.r * (CO_HUY.includes(e.tt()) ? 2.6 : 1.5) - e.sy;
    e.dx ??= 0; e.tx ??= 0; e.ty ??= 0;
  }
  tim_cho(ds_nhan, ti_le);
  for (const e of ds_nhan) {
    e.dx = Math.abs(e.dx - e.tx) < 0.5 ? e.tx : damp(e.dx, e.tx, 10, dt); e.dy = Math.abs(e.dy - e.ty) < 0.5 ? e.ty : damp(e.dy, e.ty, 10, dt);
    const tf = `translate(${Math.round(e.dx)}px, ${Math.round(e.goc + e.dy)}px) scale(${ti_le})`;
    if (tf !== e.shownTransform) { e.shownTransform = tf; e.el.style.transform = tf; }
  }
}
