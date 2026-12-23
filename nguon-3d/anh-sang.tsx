// Thay src/office/Lights.tsx của repo gốc: vẫn các đèn đó, nhưng nắng, đèn và màu trời đổi theo giờ (gio-sang.js).
import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { Environment, Lightformer } from '@react-three/drei';
import * as THREE from 'three';
import { DESK_CLUSTERS, PLACES } from '../src/office/layout.ts';
import type { QualityConfig } from '../src/office/runtime.ts';
import { anh_sang, gio_canh } from './gio-sang.js';

/** Màu trời ngoài cửa sổ, Windows.tsx dùng chung. */
export const TROI = new THREE.Color();
const { toi, kieu_sang } = (globalThis as any).MAU as { toi: boolean; kieu_sang: string }, tu_dong = kieu_sang !== 'app';

export function Lights({ config }: { config: QualityConfig }) {
  const nen = useRef<THREE.AmbientLight>(null), troi = useRef<THREE.HemisphereLight>(null), nang = useRef<THREE.DirectionalLight>(null), truoc = useRef<THREE.DirectionalLight>(null), den = useRef<THREE.Group>(null);
  const scene = useThree((s) => s.scene), luc_cuoi = useRef(-1);

  useEffect(() => {
    const bong = nang.current!.shadow, cam = bong.camera;
    [cam.left, cam.right, cam.top, cam.bottom, cam.near, cam.far] = [-22, 22, 18, -18, 1, 70];
    cam.updateProjectionMatrix();
    bong.bias = -0.0004; bong.normalBias = 0.03; bong.radius = config.quality === 'high' ? 5 : 3;
    bong.mapSize.set(config.shadowMapSize, config.shadowMapSize);
    bong.map?.dispose(); bong.map = null; bong.needsUpdate = true;
  }, [config]);

  useFrame(({ clock }) => {
    if (luc_cuoi.current >= 0 && clock.elapsedTime - luc_cuoi.current < 0.25) return;
    luc_cuoi.current = clock.elapsedTime;
    const s = anh_sang(gio_canh(kieu_sang, new Date(), toi)), h = s.huong * Math.PI / 180, c = s.cao * Math.PI / 180;
    nang.current!.position.set(-Math.sin(h) * Math.cos(c), Math.sin(c), -Math.cos(h) * Math.cos(c)).multiplyScalar(20.7);
    nang.current!.color.set(s.mau_nang); nang.current!.intensity = s.nang;
    // ánh sáng tự động: đêm hạ sáng chung xuống cho đèn nổi lên. "Theo app" giữ độ sáng như cũ, mức Nhẹ không có đèn phụ nên chỉ tối nhẹ
    const mo = tu_dong ? 1 - (config.pointLights ? 0.62 : 0.25) * s.den : 1;
    nen.current!.intensity = s.nen * mo; troi.current!.intensity = s.troi * mo; scene.environmentIntensity = s.moi_truong * mo; truoc.current!.intensity = 0.55 * mo;
    TROI.set(s.mau_troi); if (config.glow > 1) TROI.multiplyScalar(1 + 0.35 * (1 - s.den));
    for (const d of (den.current?.children ?? []) as THREE.PointLight[]) {
      d.intensity = THREE.MathUtils.lerp(d.userData.ngay, d.userData.dem, s.den); d.distance = THREE.MathUtils.lerp(5.5, 11, s.den);
    }
  });

  const cay = PLACES.floorLamp, bep = PLACES.island;
  const moi_truong = useMemo(() => (
    <Environment resolution={64} frames={1}>
      <color attach="background" args={['#2a2723']} />
      <Lightformer form="rect" intensity={2.2} color="#fff1dc" position={[0, 8, 0]} rotation-x={Math.PI / 2} scale={[20, 14, 1]} />
      <Lightformer form="rect" intensity={1.4} color="#ffd9b0" position={[-10, 3, 0]} rotation-y={Math.PI / 2} scale={[14, 4, 1]} />
      <Lightformer form="rect" intensity={0.8} color="#cfe0ff" position={[10, 4, 6]} rotation-y={-Math.PI / 2} scale={[12, 5, 1]} />
      <Lightformer form="ring" intensity={1.2} color="#77dd77" position={[0, 4, -10]} scale={3} />
    </Environment>), []);
  return <>
    <ambientLight ref={nen} color="#fff4e6" />
    <hemisphereLight ref={troi} args={['#eef3ff', '#7a6450', 1]} />
    <directionalLight ref={nang} castShadow={config.shadows} />
    <directionalLight ref={truoc} position={[14, 10, 16]} color="#d6e4ff" />
    {config.pointLights && <group ref={den}>
      <pointLight position={[cay.x, 1.5, cay.z]} decay={2} color="#ffc98a" userData={{ ngay: 2.6, dem: 16 }} />
      <pointLight position={[bep.x, 2, bep.z]} decay={2} color="#ffd9a0" userData={{ ngay: 2.2, dem: 16 }} />
      {/* đèn treo trên hai cụm bàn, chỉ có khi ánh sáng tự động: "Theo app" giữ như cũ */}
      {tu_dong && DESK_CLUSTERS.map((b, i) => <pointLight key={i} position={[b.xs.reduce((t, x) => t + x, 0) / b.xs.length, 2.1, b.cz]} decay={2} color="#ffe2b0" userData={{ ngay: 0, dem: 14 }} />)}
    </group>}
    {moi_truong}
  </>;
}
