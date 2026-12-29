#!/usr/bin/env python3
"""Grab frames (by index) from a clip into one image. Usage: grab.py <clip.mp4> <out.jpg> <w> <f1,f2,...> [crop x0,y0,x1,y1 in 1280 coords]"""
import subprocess, sys
import cv2, numpy as np
v, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
idx = [int(x) for x in sys.argv[4].split(",")]
crop = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
sel = "+".join(f"eq(n\\,{i})" for i in idx)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"select='{sel}'", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
n = len(raw) // (1280 * 720 * 3)
fr = np.frombuffer(raw[: n * 1280 * 720 * 3], np.uint8).reshape(n, 720, 1280, 3)
tiles = []
for k in range(n):
    f = fr[k]
    if crop:
        f = f[crop[1]:crop[3], crop[0]:crop[2]]
    h = int(round(f.shape[0] * w / f.shape[1]))
    f = cv2.resize(f, (w, h))
    cv2.putText(f, f"f{idx[k]}", (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    tiles.append(f)
cols = max(1, 1920 // w)
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.concatenate([np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)], 0), [cv2.IMWRITE_JPEG_QUALITY, 90])
