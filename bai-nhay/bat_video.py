"""Video một người nhảy -> vị trí 33 điểm trên người ở từng khung hình (MediaPipe của Google, chạy ngay trên máy, không gửi video đi đâu).
python bat_video.py <video> <mô hình .task> <tệp ra .json> <từ giây> <đến giây>"""
import json
import sys

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

DIEM = {"mui": 0, "tai.L": 7, "tai.R": 8, "vai.L": 11, "vai.R": 12, "khuyu.L": 13, "khuyu.R": 14, "co_tay.L": 15, "co_tay.R": 16, "hong.L": 23, "hong.R": 24,
        "goi.L": 25, "goi.R": 26, "co_chan.L": 27, "co_chan.R": 28, "got.L": 29, "got.R": 30, "mui_chan.L": 31, "mui_chan.R": 32}
video, mo_hinh, ra, tu, den = sys.argv[1:4] + [float(x) for x in sys.argv[4:6]]
doc = cv2.VideoCapture(video)
fps = doc.get(cv2.CAP_PROP_FPS) or 30
with open(mo_hinh, "rb") as f:  # đọc sẵn: thư viện không mở được đường dẫn có dấu
    lua_chon = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_buffer=f.read()), running_mode=vision.RunningMode.VIDEO)
khung, ro, i = [], [], -1
with vision.PoseLandmarker.create_from_options(lua_chon) as may:
    while True:
        co, hinh = doc.read()
        i += 1
        if not co or i / fps > den:
            break
        if i / fps < tu:
            continue
        kq = may.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(hinh, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps))
        if kq.pose_world_landmarks:
            d = kq.pose_world_landmarks[0]
            khung.append([[d[k].x, -d[k].y, -d[k].z] for k in DIEM.values()])
            ro.append([d[k].visibility for k in DIEM.values()])
        elif khung:
            khung.append(khung[-1])  # mất dấu một lúc thì giữ dáng cũ
            ro.append([0] * len(DIEM))
if len(khung) < fps:
    sys.exit("Không thấy người trong đoạn này (cần ít nhất 1 giây). Chọn đoạn khác hoặc video thấy rõ cả người.")
ro = np.median(np.array(ro), 0)
chan = [k for k, t in enumerate(DIEM) if t.startswith(("goi", "co_chan"))]
with open(ra, "w", encoding="utf-8") as f:
    json.dump({"fps": fps, "co_chan": bool(ro[chan].min() > 0.5), "diem": {t: [k[n] for k in khung] for n, t in enumerate(DIEM)}}, f)
print(f"Bắt được {len(khung) / fps:.1f} giây, độ rõ trung bình {ro.mean():.2f}, {'thấy' if ro[chan].min() > 0.5 else 'KHÔNG thấy rõ'} chân")
