#!/usr/bin/env python3
"""Print mean absolute consecutive-frame differences to detect duplicated frames (e.g. 25p carried in 30p).

Usage: python -I frame_diffs.py <video> <t0> <t1>
"""
import sys

import cv2
import numpy as np

cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
t0, t1 = float(sys.argv[2]), float(sys.argv[3])
cap.set(cv2.CAP_PROP_POS_FRAMES, int(t0 * fps))
prev, diffs = None, []
for i in range(int((t1 - t0) * fps)):
    ok, fr = cap.read()
    if not ok:
        break
    g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32)
    if prev is not None:
        diffs.append(float(np.abs(g - prev).mean()))
    prev = g
d = np.array(diffs)
print("fps", fps, "n", len(d))
print(" ".join(f"{x:.2f}" for x in d[:90]))
low = d < 0.25 * np.median(d)
print("near-duplicate fraction", low.mean(), "indices", np.nonzero(low)[0][:40])
