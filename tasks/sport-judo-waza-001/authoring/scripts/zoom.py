#!/usr/bin/env python3
"""Zoomed source frames for technique verification: frames at compilation times t (scaled to the
delivered 1280x720 first), cropped to x0,y0,x1,y1 (1280x720 coords), tiled.
Usage: zoom.py <video_id> <out.jpg> <t0:t1:step | t1,t2,...> <x0,y0,x1,y1> [tile_w=480] [cols=4]"""
import sys, subprocess, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
vid, out, ts, crop = sys.argv[1], sys.argv[2], sys.argv[3], [int(v) for v in sys.argv[4].split(",")]
tw = int(sys.argv[5]) if len(sys.argv) > 5 else 480
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 4
if ":" in ts:
    a, b, s = (float(v) for v in ts.split(":"))
    ts = [a + k * s for k in range(int(round((b - a) / s)) + 1)]
else:
    ts = [float(v) for v in ts.split(",")]
a = min(ts)
n = int(round((max(ts) - a) * 25)) + 2
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", str(ROOT / "data_raw" / vid / f"{vid}.mp4"),
                      "-frames:v", str(n), "-vf", "scale=1280:720:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
tiles = []
for t in ts:
    i = min(len(fr) - 1, int(round((t - a) * 25)))
    f = fr[i][crop[1]:crop[3], crop[0]:crop[2]]
    th = int(round(f.shape[0] * tw / f.shape[1]))
    f = cv2.resize(f, (tw, th), interpolation=cv2.INTER_CUBIC)
    cv2.putText(f, f"{t:.2f}", (4, 18), 0, 0.6, (0, 0, 0), 3)
    cv2.putText(f, f"{t:.2f}", (4, 18), 0, 0.6, (0, 255, 255), 1)
    tiles.append(f)
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.concatenate([np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)], 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
