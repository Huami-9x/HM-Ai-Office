// Trang trong khung "Văn phòng 3D" của app. Mở riêng trang này thì chạy đội giả để xem thử.
// Địa chỉ: ?chu_de=<mã>&loai=sang|toi&anh_sang=app|gio_that|vong_gio (đổi thì app nạp lại khung, vì cảnh ghi màu vào khối hình lúc dựng).
// App (giao_dien/js/van-phong-3d.js) gửi { loai: 'doi', doi: Nguoi[], chon, do_dep: 'cao'|'vua'|'nhe' }, tin đầu tiên tới thì mới dựng cảnh. Khung gửi { loai: 'san_sang' }, { loai: 'chon', ma }, { loai: 've_van_phong' }.
import { createRoot } from 'react-dom/client';
import * as THREE from 'three';
import { DESK_COUNT, type AgentSnapshot, type AgentState } from '../shared/protocol.ts';
import { messages } from '../src/i18n/index.ts';
import { ROADMAP } from '../src/office/roadmap.ts';
import { useOfficeStore } from '../src/state/store.ts';
import './trang.css';

export interface Nguoi { ma: string; ten: string; vai: string; mau: string; tt: string; lam?: string; nv?: string }
export interface TinDoi { loai: 'doi'; doi: Nguoi[]; chon?: string | null; do_dep?: string }
const TRANG_THAI: Record<string, AgentState> = { nghi: 'available', lam: 'working', cho: 'waiting', xong: 'done', loi: 'error', mat: 'disconnected' };

// ---------- màu theo chủ đề, phải đặt trước khi nạp cảnh ----------
const q = new URLSearchParams(location.search), toi = q.get('loai') === 'toi', goc = document.documentElement;
goc.dataset.chuDe = q.get('chu_de') || 'van_phong_sang'; goc.dataset.loai = toi ? 'toi' : 'sang';
const bien = (t: string) => new THREE.Color(getComputedStyle(goc).getPropertyValue(t).trim());
const pha = (a: string, b: string, k: number) => '#' + bien(a).lerp(b[0] === '#' ? new THREE.Color(b) : bien(b), k).getHexString();
Object.assign(globalThis, { MAU: { toi, kieu_sang: q.get('anh_sang') ?? 'app', nem: pha('--nhan', toi ? '#000000' : '--mat', toi ? 0.1 : 0.4), nhan: pha('--nhan', '#ffffff', toi ? 0 : 0.4), bang: {
  wall: toi ? pha('--vien', '#ffffff', 0.12) : pha('--chip', '#ffffff', 0.3), wallSage: toi ? pha('--vien', '#ffffff', 0.06) : pha('--chip', '--nhan', 0.12),
  sage: pha('--nhan', toi ? '#000000' : '--mat', 0.35), sageDark: pha('--nhan', '#000000', 0.25), teal: pha('--nhan', toi ? '#000000' : '--mat', 0.25), tealDark: pha('--nhan', '#000000', 0.3),
} } });

// ---------- chữ ----------
Object.assign(messages.en, { 'state.available': 'Đang nghỉ', 'state.working': 'Đang làm', 'state.waiting': 'Chờ bạn duyệt', 'state.done': 'Xong việc', 'state.error': 'Gặp lỗi', 'state.disconnected': 'Chưa kết nối', 'state.unknown': 'Chưa rõ',
  'roadmap.title': 'KẾ HOẠCH', 'roadmap.subtitle': '', 'kh.1': 'Lập kế hoạch', 'kh.2': 'Làm', 'kh.3': 'Kiểm tra', 'kh.4': 'Bạn duyệt',
  'fp.you': 'BẠN', 'fp.key.mouse': 'Chuột', 'fp.hint.walk': 'đi', 'fp.hint.run': 'chạy', 'fp.hint.look': 'nhìn quanh', 'fp.hint.exit': 'thoát', 'fp.hint.back': 'quay lại',
  'fp.hint.talk': 'nói chuyện', 'fp.hint.view': 'xem màn hình của người này', 'fp.hint.clickToLook': 'Bấm vào phòng để nhìn quanh bằng chuột', 'fp.agentView.banner': 'Đang xem màn hình của {name}',
  'fp.monitor.title': 'đang chạy', 'fp.monitor.log': 'nhật ký', 'fp.monitor.task': 'Vai trò', 'fp.monitor.tool': 'Đang làm', 'fp.monitor.file': 'Tệp', 'fp.monitor.fileHidden': '—', 'fp.monitor.noLog': '', 'fp.monitor.stats': '' });
(ROADMAP as { key: string }[]).splice(0, 99, ...[1, 2, 3, 4].map((i) => ({ key: `kh.${i}` })));

// ---------- đội ----------
const kho = useOfficeStore.getState, MUC: Record<string, 'high' | 'medium' | 'low'> = { cao: 'high', vua: 'medium', nhe: 'low' };
kho().updateSettings({ locale: 'en', animations: true, showLabels: true, quality: 'medium' });
let da_ve = false, tu_app = false;  // app đổi người đang chọn thì không báo ngược lại
const ban = new Map<string, number>();
/** Người còn ở lại giữ nguyên bàn; hết bàn (-1) thì ngồi sofa với laptop, có bàn trống thì về bàn. */
function xep_ban(ma: string) {
  let b = ban.get(ma) ?? -1;
  if (b < 0) { const co = new Set(ban.values()); b = Array.from({ length: DESK_COUNT }, (_, i) => i).find((i) => !co.has(i)) ?? -1; ban.set(ma, b); }
  return b;
}
function nhan(tin: TinDoi) {
  const con = new Set(tin.doi.map((n) => n.ma)), cu = kho().agents, luc = Date.now();
  for (const ma of Object.keys(cu)) if (!con.has(ma)) { ban.delete(ma); kho().removeAgent(ma); }
  for (const n of tin.doi) {
    const state = TRANG_THAI[n.tt] ?? 'unknown', truoc = cu[n.ma];
    kho().upsertAgent({ key: n.ma, provider: 'demo', kind: 'main', sessionId: n.ma, shortId: n.ma, name: n.ten, role: n.vai, color: n.mau, nv: n.nv, deskIndex: xep_ban(n.ma), state,
      stateSince: truoc?.state === state ? truoc.stateSince : luc, currentTool: n.lam || undefined, currentTask: n.vai, createdAt: 0, lastEventAt: luc, toolCount: 0, errorCount: 0, recent: [], simulated: true } as unknown as AgentSnapshot);
  }
  const quality = MUC[tin.do_dep ?? ''] ?? 'medium';
  if (quality !== kho().settings.quality) kho().updateSettings({ quality });
  if (!da_ve) { da_ve = true; createRoot(document.getElementById('root')!).render(<Trang />); }
  if (tin.chon !== undefined && tin.chon !== kho().selectedKey) { tu_app = true; kho().select(tin.chon); tu_app = false; }
}

const trong_khung = window.parent !== window, gui = (tin: object) => { if (trong_khung) window.parent.postMessage(tin, location.origin); };
addEventListener('message', (e) => { if (trong_khung && e.source === window.parent && e.origin === location.origin && e.data?.loai === 'doi') nhan(e.data); });
useOfficeStore.subscribe((s, truoc) => {
  if (s.chatKey) { s.closeChat(); s.select(null); s.select(s.chatKey); }  // đi dạo, bấm E cạnh một người
  else if (!tu_app && s.selectedKey && s.selectedKey !== truoc.selectedKey) gui({ loai: 'chon', ma: s.selectedKey });
});
addEventListener('keydown', (e) => { if (e.key === 'Escape' && kho().viewMode !== 'overview') kho().setView('overview'); });

const [{ default: OfficeCanvas }, { FirstPersonHud }] = await Promise.all([import('../src/office/OfficeCanvas.tsx'), import('../src/app/FirstPersonHud.tsx'),
  document.fonts.load('400 20px "Be Vietnam Pro"', 'ệ'), document.fonts.load('700 20px "Be Vietnam Pro"', 'ệ')]);

function Trang() {
  const s = useOfficeStore();
  return <>
    <OfficeCanvas variant="app" />
    {s.viewMode !== 'overview' ? <FirstPersonHud /> : <div className="nut-canh">
      <button onClick={() => s.setView('firstPerson')}>Đi dạo trong phòng</button>
      <button aria-label="Xoay trái" title="Xoay trái" onClick={() => s.camera('rotateLeft')}>⟲</button><button aria-label="Xoay phải" title="Xoay phải" onClick={() => s.camera('rotateRight')}>⟳</button>
      <button onClick={() => s.camera('reset')}>Vừa màn hình</button>
    </div>}
  </>;
}
if (trong_khung) gui({ loai: 'san_sang' }); else (await import('./doi-gia.ts')).chay(nhan);
