// Đóng gói cảnh của vitormenoli/agent-office-3d (MIT): thay màu, chữ, nhân vật lúc đóng gói, không sửa mã gốc trong src/.
// Chạy bằng dong-goi.ps1, tệp này nằm ở <repo gốc>/cua-minh/.
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';

const G = '(globalThis as any)';
const THAY = {
  'office/characters/Character.tsx': JSON.parse(readFileSync(new URL('thay-nhan-vat.json', import.meta.url), 'utf8')),
  'office/materials.ts': [
    ["export const BRAND = '#77DD77';", `export const BRAND: string = ${G}.MAU?.nhan ?? '#77DD77';`],
    ["export type Finish =", `Object.assign(PALETTE, ${G}.MAU?.bang);\nexport type Finish =`],
  ],
  'office/Scene.tsx': [['const deselect = () => useOfficeStore.getState().select(null);', 'const deselect = () => {}; // đóng chat ở app thì mới bỏ chọn'],
    ["from './Lights.tsx'", "from '../../cua-minh/anh-sang.tsx'"],
    ['      <color attach="background" args={[BACKGROUND]} />\n', ''], ["<PostFX vignette={variant === 'app'} />", '<PostFX vignette={false} />']],
  'office/OfficeCanvas.tsx': [
    ['alpha: false', 'alpha: true'],
    ['gl.setClearColor(BACKGROUND, 1);', `gl.setClearColor(BACKGROUND, 0); `],
    ['        {onRetry && (', '        <button type="button" onClick={() => window.parent.postMessage({ loai: "ve_van_phong" }, location.origin)}>Về bố cục Văn phòng</button>\n        {onRetry && ('],
  ],
  // Góc nhìn thoải hơn (22 độ thay vì 45): thấy đủ mặt hàng ngồi sau, nhãn ít chồng. Hai số còn lại để vừa khít cả phòng ở góc đó.
  'office/camera/CameraRig.tsx': [['w < h ? 32.5 : 30', '32.6'], ['19.5 : 18.4', '19.5 : 17.4'], ['const DEFAULT_AZIMUTH = Math.PI / 4;', 'const DEFAULT_AZIMUTH = THREE.MathUtils.degToRad(22);'],
    ['new THREE.Vector3(-0.6, 0.5, -0.7)', 'new THREE.Vector3(-0.3, 0.7, -0.8)']],
  'office/furniture/Windows.tsx': [
    ["import { skyTexture } from '../textures.ts';", "import { skyTexture } from '../textures.ts';\nimport { TROI } from '../../../cua-minh/anh-sang.tsx';\nimport { KINH } from '../../../cua-minh/khu-vuc.ts';"], ['{GLASS_WALLS.map(', '{[...GLASS_WALLS, ...KINH].map('],
    ['sky.color.setScalar(glow > 1 ? 1.35 : 1);', 'sky.color = TROI;'],
  ],
  'office/characters/AgentLabel.tsx': [
    // <Html> tự chọn khung cha, mà khung đó đổi khi cảnh nối xong sự kiện: nhãn bị gắn hai lần và nhãn đầu tiên mất (removeChild). Chỉ sẵn khung cố định.
    ["import { useFrame } from '@react-three/fiber';", "import { useFrame, useThree } from '@react-three/fiber';"],
    ['  const layout = useLabelLayout();\n', '  const layout = useLabelLayout();\n  const ve = useThree((s) => s.gl.domElement), [cha] = useState(() => ({ current: ve.parentElement! }));\n'],
    ["import { useEffect, useRef } from 'react';", "import { useEffect, useRef, useState } from 'react';"],
    ['<Html zIndexRange', '<Html portal={cha} zIndexRange'],
    ['        key: agent.key,\n', '        key: agent.key, tt: () => sim.state,\n'],
    ['aria-label={`${agent.name} — ${stateText}`}', 'aria-label={`${agent.name}, ${stateText}`} data-tt={agent.state} data-chon={selected || undefined}'],
  ],
  'office/characters/labelLayout.ts': [
    ["import { createContext", "import { xep } from '../../../cua-minh/xep-nhan.ts';\nimport { createContext"],
    ['    // Nearest-to-camera labels', '    return xep(list, camera, height, scale, delta);\n    // Nearest-to-camera labels'],
  ],
  // Giãn bàn để người và nhãn đỡ chồng lên nhau (38 bài kiểm tra đường đi của repo vẫn đạt).
  'office/layout.ts': [['xs: [0.4, 2.0, 3.6]', 'xs: [-0.4, 2.0, 4.4]'], ['cx: 8.4, cz: 2.6, xs: [7.6, 9.2]', 'cx: 8.8, cz: 1.9, xs: [7.6, 10]'],
    // Đèn thả treo giữa hai bàn, không treo trước mặt người ngồi sau.
    ['c.xs.map((x) => ({ x, z: c.cz, kind', 'c.xs.slice(1).map((x, i) => ({ x: (x + c.xs[i]) / 2, z: c.cz, kind'],
    // Dãy tường sau xếp lại cho đủ chỗ hai cabin: tủ máy chủ, cabin, kệ sách, logo.
    ["serverRack: { x: -4.9,", "serverRack: { x: -5.57,"], ["bookshelf: { x: -2.4,", "bookshelf: { x: -1.5,"], ["credenza: { x: 1.2,", "credenza: { x: 1.35,"], ["logo: { x: 1.2,", "logo: { x: 1.35,"],
    ["{ x: -4.0, z: -8.6, size: 's', variant: 2 }", "{ x: 12.6, z: -1.95, size: 's', variant: 2 }"],
    // Các khu thêm (khu-vuc.ts): cabin tập trung, góc đọc sách, góc máy in, khoảng trống trước thay bàn cà phê.
    ["export type PoiActivity =", "export type PoiActivity = 'nhay' | 'laptop' | 'goi_dien' |"],
    ["export const FLOOR =", "import { CHO_DUNG, CHO_NGOI, VAT_CAN } from '../../cua-minh/khu-vuc.ts';\nexport const FLOOR ="],
    ["    rectAt(p.cafeTable.x, p.cafeTable.z, p.cafeTable.r * 2, p.cafeTable.r * 2, 'cafe-table'),\n", "    ...VAT_CAN.map((v) => rectAt(...v)),\n"],
    ["    ...CAFE_CHAIRS.map((c, i) => sitPoi(`cafe-${i + 1}`, c, 0.47, c.yaw, null, 'mug', [8, 13])),\n", "    ...CHO_NGOI.map((c) => sitPoi(...c)),\n    ...CHO_DUNG.map((c) => standPoi(...c)),\n"],
    ["    standPoi('loiter-4', { x: 6.4, z: 6.6 }, PI, 'idle', [4, 7]),\n    standPoi('loiter-5', { x: -4.4, z: -6.0 }, PI / 2, 'idle', [4, 7]),\n", ""]],
  // Người rảnh ra khoảng trống nhảy, tập (dong-tac.js), vào cabin gọi điện. Đã có người nhảy thì người khác dễ ra theo.
  'office/characters/crowd.ts': [["  | 'puzzled';", "  | 'puzzled'\n  | 'nhay'\n  | 'goi_dien';"],
    ["      if (p.activity === 'idle') return 0.6;\n", "      if (p.activity === 'idle') return 0.6;\n      if (p.activity === 'nhay') return POIS.some((o) => o.activity === 'nhay' && this.isReserved(`poi:${o.id}`)) ? 3 : 1;\n"],
    // Tới đúng điểm rẽ rồi mới rẽ: rẽ sớm 3 cm thì đường thẳng tới điểm sau quẹt vào góc đồ đạc.
    ["      if (arriveSlow) {\n        s.x = tx;\n        s.z = tz;\n      }\n", "      s.x = tx;\n      s.z = tz;\n"]],
  'office/furniture/zones.ts': [["import { buildFrontArea }", "import { dung_khu } from '../../../cua-minh/khu-vuc.ts';\nimport { buildFrontArea }"], ["  cafe(kit);\n", "  dung_khu(kit);\n"], ["const fabLight = '#5d8f87';", `const fabLight: string = ${G}.MAU?.nem ?? '#5d8f87';`]],
  'office/strings.ts': [
    ["'3D view unavailable'", "'Máy này chưa mở được cảnh 3D'"], ["'The 3D office hit a problem'", "'Cảnh 3D gặp lỗi'"],
    ["'Your browser or device does not support WebGL, so the 3D office cannot be displayed. Try a recent version of Chrome, Edge, Firefox or Safari with hardware acceleration enabled.'", "'Card màn hình hoặc trình điều khiển không hỗ trợ. Đội vẫn làm việc bình thường, bạn dùng bố cục khác nhé.'"],
    ["'Something went wrong while rendering the scene. Your agents are still being tracked.'", "'Đội vẫn làm việc bình thường. Bấm nút dưới để mở lại cảnh.'"],
    ["'The graphics context was lost (the GPU may have been reset).'", "'Card màn hình vừa khởi động lại. Đội vẫn làm việc bình thường.'"],
    ["'Reload 3D view'", "'Mở lại cảnh 3D'"], ["'3D office with your agents'", "'Văn phòng 3D của đội'"],
  ],
  'office/furniture/RoadmapBoard.tsx': [["'github.com/vitormenoli/agent-office-3d'", "''"]],
  'office/textures.ts': [
    ['\'"Space Grotesk Variable", "Space Grotesk", ui', '\'"Be Vietnam Pro", ui'], ['\'"JetBrains Mono Variable", "JetBrains Mono", ui', '\'"Be Vietnam Pro", ui'],
    ["fillText('Agent Office'", "fillText('HM Ai Office'"], ["measureText('Agent Office')", "measureText('HM Ai Office')"], ["fillText(' 3D'", "fillText(''"],
    ['your ai agents · your virtual office', 'đội AI của bạn, mỗi người một việc'],
    ["'SHIP IT'", "'XONG RỒI'"], ["'git push --tags'", "'chờ bạn duyệt'"], ["'form · function'", "'gọn · dễ dùng'"],
    ["'  hello,'", "'  xin'"], ["'  world'", "'  chào'"], ["'// it compiles'", "'// chạy được'"], ["'// on my machine'", "'// trên máy tôi'"],
    ["'touch grass'", "'ra ngoài chơi'"], ["'Sprint board'", "'Bảng việc'"], ["'velocity ↑ 12%'", "''"],
  ],
};
const da_thay = new Set();
const thay = {
  name: 'thay-mau-chu', enforce: 'pre',
  transform(ma, id) {
    const tep = Object.keys(THAY).find((t) => id.replaceAll('\\', '/').split('?')[0].endsWith('/src/' + t));
    if (!tep) return;
    ma = ma.replaceAll('\r\n', '\n');
    for (const [cu, moi] of THAY[tep]) {
      if (ma.split(cu).length !== 2) throw new Error(`${tep}: "${cu}" có ${ma.split(cu).length - 1} chỗ, cần đúng 1`);
      ma = ma.replace(cu, () => moi);
    }
    da_thay.add(tep); return { code: ma, map: null };
  },
  buildEnd(loi) { const sot = Object.keys(THAY).filter((t) => !da_thay.has(t)); if (!loi && sot.length) throw new Error('chưa thay: ' + sot); },
};
// Giấy phép của repo gốc, và mã băm từng tệp nguồn để bài kiểm tra biết bản đóng gói có cũ không.
const kem_theo = {
  name: 'kem-theo',
  generateBundle() {
    this.emitFile({ type: 'asset', fileName: 'LICENSE-agent-office-3d.txt', source: readFileSync(import.meta.dirname + '/../LICENSE', 'utf8') });
    this.emitFile({ type: 'asset', fileName: 'NGUON.txt', source: readdirSync(import.meta.dirname).sort().map((t) =>
      createHash('sha256').update(readFileSync(import.meta.dirname + '/' + t, 'latin1').replaceAll('\r\n', '\n'), 'latin1').digest('hex') + '  ' + t).join('\n') + '\n' });
  },
};
export default defineConfig({
  root: import.meta.dirname, base: './', publicDir: false,
  plugins: [thay, react(), tailwindcss(), kem_theo],
  define: { __DEPLOY_TARGET__: '"pages"', __APP_VERSION__: '"hm"' },
  build: { license: { fileName: 'GIAY-PHEP-THU-VIEN.md' }, emptyOutDir: true, chunkSizeWarningLimit: 4000 },
});
