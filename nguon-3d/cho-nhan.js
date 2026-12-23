// Tìm chỗ cho nhãn tên: sát trên đầu, né nhãn khác và mặt người khác, trên đầu chật thì xuống ngang thân.
// Mỗi nhãn: sx, sy là điểm neo; goc là độ lệch để nằm sát trên đầu; hy, r là tâm và bán kính đầu; w, h là cỡ. Kết quả ghi vào tx, ty (độ dời, px).
const HO = 4;

export function tim_cho(ds, ti_le) {
  ds.sort((a, b) => b.hy - a.hy);  // người ngồi trước chọn trước, người sau né theo
  ds.forEach((e, i) => {
    const w = e.w * ti_le, h = e.h * ti_le;
    const gia = (dx, dy) => {
      const x = e.sx + dx, y1 = e.sy + e.goc + dy, y0 = y1 - h;
      let g = Math.abs(dx) * 0.5 + Math.abs(dy) * 0.7 - (dx === e.tx && dy === e.ty ? 12 : 0);  // chỗ đang đứng được ưu tiên để nhãn khỏi nhảy qua lại
      ds.forEach((o, j) => {
        const r = o.r * 0.8;  // chỉ tính phần mặt, chạm mép tóc thì được
        if (j !== i) g += 250 * Math.max(0, Math.min(x + w / 2, o.sx + r) - Math.max(x - w / 2, o.sx - r)) * Math.max(0, Math.min(y1, o.hy + r) - Math.max(y0, o.hy - r)) / (4 * r * r);
        if (j < i) { const oy = o.sy + o.goc + o.ty; if (Math.abs(x - o.sx - o.tx) < (w + o.w * ti_le) / 2 + HO && y0 < oy + HO && y1 > oy - o.h * ti_le - HO) g += 1000; }
      });
      return g;
    };
    let tot = Infinity, tx = 0, ty = 0;
    const thu = (dx, dy, them) => { const g = gia(dx, dy) + them; if (g < tot) { tot = g; tx = dx; ty = dy; } };
    const duoi = Math.round((e.r * 2.6 + h) / 8) * 8;  // vừa qua khỏi cằm
    for (const k of [0, -0.2, 0.2, -0.4, 0.4]) {
      const dx = Math.round(k * w);
      for (let n = 0; n * 5.6 < tot && n < 60; n++) thu(dx, -n * 8, 0);
      for (let n = 0; n < 4; n++) thu(dx, duoi + n * 8, 28 - duoi * 0.7);
    }
    e.tx = tx; e.ty = ty;
  });
}
