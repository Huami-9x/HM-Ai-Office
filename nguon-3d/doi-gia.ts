// Đội giả để xem thử cảnh khi mở riêng trang, không nằm trong app. Đổi việc ngẫu nhiên, thỉnh thoảng có người xin duyệt.
import type { Nguoi, TinDoi } from './trang.tsx';

const CLAUDE = '#F28C5E', AGY = '#62AAFF', CODEX = '#4CC38A', DEEPSEEK = '#B3A1FF';
const DOI: [string, string, string, string][] = [
  ['Trưởng nhóm', 'Quản lý dự án', CLAUDE, 'quan-ly-du-an-it-pm'], ['Lập trình', 'Lập trình viên', CLAUDE, 'lap-trinh-vien-full-stack'], ['Giao diện', 'Thiết kế UI-UX', AGY, 'thiet-ke-ui-ux'],
  ['Kiểm thử', 'Kiểm thử phần mềm', CODEX, 'kiem-thu-phan-mem-qa'], ['Nội dung', 'Chuyên viên nội dung', DEEPSEEK, 'chuyen-vien-noi-dung'], ['Dữ liệu', 'Kỹ sư dữ liệu', AGY, 'ky-su-du-lieu'], ['Phân tích', 'Phân tích kinh doanh', CLAUDE, 'phan-tich-kinh-doanh'],
];
const BUOC = ['Đọc gio-hang.js', 'Đang suy nghĩ', 'Sửa gio-hang.js', 'Chạy lệnh: npm test', 'Tìm tinh_tong', 'Ghi bao-cao.md'];
const khoang = (a: number, b: number) => a + Math.random() * (b - a);

export function chay(nhan: (tin: TinDoi) => void) {
  const doi: (Nguoi & { het: number })[] = DOI.map(([ten, vai, mau, nv], i) => ({ ma: nv, ten, vai, mau, nv, tt: 'nghi', het: 2 + i * 2 }));
  let giay = 0;
  const buoc = () => {
    for (const n of doi) if (giay >= n.het) {
      const r = Math.random();
      if (n.tt === 'nghi' || n.tt === 'cho' || (n.tt === 'lam' && r < 0.75)) Object.assign(n, { tt: 'lam', lam: BUOC[Math.floor(Math.random() * BUOC.length)], het: giay + khoang(3, 12) });
      else if (n.tt === 'lam' && r < 0.85) Object.assign(n, { tt: 'cho', het: giay + 8 });
      else if (n.tt === 'lam') Object.assign(n, { tt: 'xong', lam: '', het: giay + 6 });
      else Object.assign(n, { tt: 'nghi', het: giay + khoang(12, 25) });
    }
    nhan({ loai: 'doi', doi });
    giay++;
  };
  buoc(); setInterval(buoc, 1000);
}
