#!/usr/bin/env python3
"""Detect changes of the element-name line inside the ISU 'TECHNICAL SCORE' caption (top-left).

The caption shows the last called element; each change of its text marks one newly called element.
Also writes a strip image of the caption line at every change for visual confirmation.
Usage: python -I find_caption_changes.py <video> <out_strip.png> [sample_fps]
"""
import subprocess
import sys

import cv2
import numpy as np

sfps = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
W, H = 960, 540
proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"fps={sfps},scale={W}:{H}",
                         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
y0, y1, x0, x1 = 68, 82, 42, 196          # element-name line at 960x540
hy0, hy1, hx0, hx1 = 56, 66, 45, 180      # blue 'TECHNICAL SCORE' header
prev, events, strips, i = None, [], [], 0
while True:
    buf = proc.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    hdr = fr[hy0:hy1, hx0:hx1].reshape(-1, 3).astype(int)
    present = np.mean((hdr[:, 0] > 120) & (hdr[:, 2] < 90)) > 0.6
    line = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    tes = cv2.cvtColor(fr[36:48, 195:246], cv2.COLOR_BGR2GRAY)
    binl = np.concatenate([(line < 110).ravel(), np.repeat((tes < 110).ravel(), 3)]).astype(np.uint8)
    if present:
        if prev is None or np.mean(binl != prev) > 0.03:
            events.append(i / sfps)
            strips.append(np.hstack([fr[y0 - 2:y1 + 2, x0:x1], cv2.resize(fr[36:48, 195:246], (51, y1 - y0 + 4))]))
        prev = binl
    i += 1
for k, t in enumerate(events, 1):
    print(f"{k:2d} new caption at {t:8.2f}s")
if strips:
    pad = [cv2.copyMakeBorder(s, 0, 0, 0, 120, cv2.BORDER_CONSTANT, value=(0, 0, 0)) for s in strips]
    for s, t in zip(pad, events):
        cv2.putText(s, f"{t:.1f}", (x1 - x0 + 56, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    img = np.vstack(pad)
    img = cv2.resize(img, (img.shape[1] * 2, img.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(sys.argv[2], img)
