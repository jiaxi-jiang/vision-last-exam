#!/usr/bin/env python3
"""Per-frame motion profile of a video: mean absolute consecutive-frame difference (160x90 gray) and
scene-cut flags. Prints a per-second summary. Usage: python -I motion_profile.py <video> [out.json]"""
import json
import sys

import cv2
import numpy as np

cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
prev, d, hist_d = None, [], []
ph = None
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    h = cv2.calcHist([g.astype(np.uint8)], [0], None, [32], [0, 256]).ravel()
    h /= h.sum()
    if prev is not None:
        d.append(float(np.abs(g - prev).mean()))
        hist_d.append(float(np.abs(h - ph).sum()))
    prev, ph = g, h
d, hist_d = np.array(d), np.array(hist_d)
n = len(d)
cuts = [i + 1 for i in range(n) if hist_d[i] > 0.35 and d[i] > 12]
print("fps", fps, "frames", n + 1, "cuts at s:", [round(c / fps, 2) for c in cuts])
sec = int(n / fps)
print(" ".join(f"{s}:{d[int(s*fps):int((s+1)*fps)].mean():.1f}" for s in range(sec)))
if len(sys.argv) > 2:
    json.dump(dict(fps=fps, diff=d.tolist(), cuts=cuts), open(sys.argv[2], "w"))
