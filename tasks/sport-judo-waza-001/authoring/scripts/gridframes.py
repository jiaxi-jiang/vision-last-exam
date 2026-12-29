#!/usr/bin/env python3
"""Grab source frames at given compilation times (1280x720) with an 80 px labelled grid.
Usage: gridframes.py <video_id> <out.jpg> <t1,t2,...> [cols=2]"""
import sys, subprocess, numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
vid, out, ts = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2
tiles = []
for t in ts:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(ROOT / "data_raw" / vid / f"{vid}.mp4"),
                          "-frames:v", "1", "-vf", "scale=1280:720:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    im = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3).copy()
    for g in range(0, 1280, 80):
        cv2.line(im, (g, 0), (g, 720), (0, 255, 255) if g % 320 == 0 else (0, 140, 140), 1)
        cv2.putText(im, str(g), (g + 2, 14), 0, 0.45, (0, 255, 255), 1)
    for g in range(0, 720, 80):
        cv2.line(im, (0, g), (1280, g), (0, 255, 255) if g % 320 == 0 else (0, 140, 140), 1)
        cv2.putText(im, str(g), (2, g + 14), 0, 0.45, (0, 255, 255), 1)
    cv2.putText(im, f"t={t:.2f}", (1100, 700), 0, 0.9, (0, 0, 255), 2)
    tiles.append(im)
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
rows = [np.concatenate(tiles[i:i + cols], 1) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 85])
