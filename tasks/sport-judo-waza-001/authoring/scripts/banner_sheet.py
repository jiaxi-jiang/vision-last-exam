#!/usr/bin/env python3
"""Bottom-left crops (x 0-820, y 500-720 at 720p) of the first seconds of each live segment of a
v2 plan, to check for the athlete-name banner and its flag disc.
Usage: banner_sheet.py <plan_v2.json> <out_prefix> [dt=0.25] [n=8]"""
import sys, json, subprocess, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
plan = json.loads(Path(sys.argv[1]).read_text())
cw = json.loads((ROOT / "work" / "cand_windows.json").read_text())
dt = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
n = int(sys.argv[4]) if len(sys.argv) > 4 else 8
rows = []
for tid, val in plan.items():
    if tid.startswith("_"):
        continue
    label, colour, segs = val
    for a, b, kind in segs:
        if kind != "live":
            continue
        vid = cw[tid]["v"]
        tiles = []
        for k in range(n):
            t = a + k * dt
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(ROOT / "data_raw" / vid / f"{vid}.mp4"),
                                  "-frames:v", "1", "-vf", "scale=1280:720:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                                 capture_output=True, check=True).stdout
            im = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3)[500:720, 0:820].copy()
            im = cv2.resize(im, (410, 110))
            cv2.putText(im, f"{tid} {t:.2f}", (4, 14), 0, 0.45, (0, 0, 255), 1)
            tiles.append(im)
        rows.append(np.concatenate(tiles, 1))
for i in range(0, len(rows), 16):
    cv2.imwrite(f"{sys.argv[2]}_{i // 16}.jpg", np.concatenate(rows[i:i + 16], 0), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(len(rows), "live segments")
