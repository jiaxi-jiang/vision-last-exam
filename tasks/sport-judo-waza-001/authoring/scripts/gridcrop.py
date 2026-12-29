#!/usr/bin/env python3
"""Cropped source frames (scaled to 1280x720 first) with a 40 px grid labelled in full-frame coordinates,
for placing manual mask keys.
Usage: gridcrop.py <video_id> <out.jpg> <t0:t1:step> <x0,y0,x1,y1> [scale=2] [cols=4]"""
import sys, subprocess, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
vid, out = sys.argv[1], sys.argv[2]
a, b, s = (float(v) for v in sys.argv[3].split(":"))
x0, y0, x1, y1 = (int(v) for v in sys.argv[4].split(","))
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 2
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 4
ts = [a + k * s for k in range(int(round((b - a) / s)) + 1)]
n = int(round((b - a) * 25)) + 2
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", str(ROOT / "data_raw" / vid / f"{vid}.mp4"),
                      "-frames:v", str(n), "-vf", "scale=1280:720:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
tiles = []
for t in ts:
    i = min(len(fr) - 1, int(round((t - a) * 25)))
    f = cv2.resize(fr[i][y0:y1, x0:x1], None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
    for gx in range((x0 // 40 + 1) * 40, x1, 40):
        cv2.line(f, (int((gx - x0) * sc), 0), (int((gx - x0) * sc), f.shape[0]), (0, 255, 255), 1)
        cv2.putText(f, str(gx), (int((gx - x0) * sc) + 2, 12), 0, 0.4, (0, 255, 255), 1)
    for gy in range((y0 // 40 + 1) * 40, y1, 40):
        cv2.line(f, (0, int((gy - y0) * sc)), (f.shape[1], int((gy - y0) * sc)), (0, 255, 255), 1)
        cv2.putText(f, str(gy), (2, int((gy - y0) * sc) - 2), 0, 0.4, (0, 255, 255), 1)
    cv2.putText(f, f"{t:.2f}", (4, f.shape[0] - 6), 0, 0.6, (0, 0, 255), 2)
    tiles.append(f)
h, w = tiles[0].shape[:2]
rows = (len(tiles) + cols - 1) // cols
sheet = np.zeros((rows * h, cols * w, 3), np.uint8)
for k, tl in enumerate(tiles):
    r, c = divmod(k, cols)
    sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = tl
cv2.imwrite(out, sheet)
