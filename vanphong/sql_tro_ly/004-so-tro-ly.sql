-- Sổ xem lại: thẻ nào Trợ lý đã duyệt thay hoặc để lại cho người dùng
CREATE TABLE IF NOT EXISTS duyet_thay (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  luc REAL NOT NULL,
  phong TEXT NOT NULL,
  loai TEXT NOT NULL,
  ten TEXT NOT NULL,
  chi_tiet TEXT NOT NULL,
  duoc INTEGER NOT NULL,     -- 1: đã duyệt thay, 0: để lại cho người dùng
  vi_sao TEXT NOT NULL
);
-- Lỗi của chính app, trùng thì đếm. Đã bỏ tên dự án, đường dẫn, email lúc ghi
CREATE TABLE IF NOT EXISTS loi_app (
  khoa TEXT PRIMARY KEY,
  noi TEXT NOT NULL,         -- lúc đang làm gì
  chu TEXT NOT NULL,
  cho TEXT NOT NULL,         -- chỗ trong code
  ban TEXT NOT NULL,         -- bản app gặp lần gần nhất
  lan INTEGER NOT NULL DEFAULT 1,
  dau REAL NOT NULL,
  cuoi REAL NOT NULL,
  bao REAL NOT NULL DEFAULT 0  -- lúc viết báo cáo gần nhất có lỗi này
);
