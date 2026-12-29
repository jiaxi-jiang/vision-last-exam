#!/usr/bin/env python3
"""Review sheet of an encoded clip: every `step`-th frame, tiled, labelled with the clip frame
index; 160 px grid dots in 1280x720 coordinates. Usage: clip_sheet.py <clip.mp4> <out.jpg> [step=6] [tile_w=274] [cols=7] [title]"""
import subprocess, sys
import cv2, numpy as np
v, out = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 6
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 274
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 7
title = sys.argv[6] if len(sys.argv) > 6 else v
th = int(round(tw * 9 / 16))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
n = len(raw) // (tw * th * 3)
fr = np.frombuffer(raw[: n * tw * th * 3], np.uint8).reshape(n, th, tw, 3)
tiles = []
g = tw / 1280.0
for i in range(0, n, step):
    f = fr[i].copy()
    if f.max() == 0:
        continue
    for gx in range(160, 1280, 160):
        for gy in range(160, 720, 160):
            cv2.circle(f, (int(gx * g), int(gy * g)), 1, (0, 255, 255), -1)
    cv2.putText(f, f"f{i}", (5, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3)
    cv2.putText(f, f"f{i}", (5, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    tiles.append(f)
while len(tiles) % cols:
    tiles.append(np.zeros((th, tw, 3), np.uint8))
rows = [np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)]
head = np.zeros((22, tw * cols, 3), np.uint8)
cv2.putText(head, f"{title}  ({n} frames)", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
cv2.imwrite(out, np.concatenate([head] + rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
