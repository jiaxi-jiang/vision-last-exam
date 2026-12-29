#!/usr/bin/env python3
"""Find skater-introduction name banners (blue bar, lower centre) in a low-res session VOD.

Prints the start time of every banner episode, which marks a skater taking the start position.
Usage: python -I find_banners.py <video> [step_sec]
"""
import sys

import cv2
import numpy as np

import subprocess
step = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
W, H = 256, 144
proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"fps={1/step},scale={W}:{H}",
                         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
hits = []
t = 0.0
while True:
    buf = proc.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    h, w = fr.shape[:2]
    r = fr[int(0.80 * h):int(0.835 * h), int(0.40 * w):int(0.78 * w)].reshape(-1, 3).astype(float)
    b, g, rr = r.mean(0)
    frac = np.mean((r[:, 0] > 120) & (r[:, 2] < 90) & (r[:, 1] > 70) & (r[:, 1] < 160))
    if frac > 0.6:
        hits.append(t)
    t += step
eps = []
for t in hits:
    if not eps or t - eps[-1][1] > 20:
        eps.append([t, t])
    else:
        eps[-1][1] = t
for a, b in eps:
    print(f"{a:8.0f} {b:8.0f}  {int(a // 3600)}:{int(a % 3600 // 60):02d}:{int(a % 60):02d}  dur {b - a:.0f}s")
