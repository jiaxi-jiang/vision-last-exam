#!/usr/bin/env python3
"""Per-file temporal-resolution probe: consecutive-frame mean absolute difference (grey, 320 px wide),
fraction of near-duplicate frames, and a combing index (interlace residue: energy of odd-even row
differences relative to row-pair differences two apart).

Usage: python -I frame_diffs.py <video> [<video> ...]
"""
import sys

import cv2
import numpy as np

for path in sys.argv[1:]:
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    prev, diffs, comb = None, [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        a = np.abs(g[1:-1] - 0.5 * (g[:-2] + g[2:])).mean()
        b = np.abs(g[2:] - g[:-2]).mean() + 1e-6
        comb.append(a / b)
        s = cv2.resize(g, (320, int(320 * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_AREA)
        if prev is not None:
            diffs.append(float(np.abs(s - prev).mean()))
        prev = s
    d = np.array(diffs)
    dup = (d < 0.5).mean()
    pattern = "".join("D" if x < 0.5 else "." for x in d[:60])
    print(f"{path.split('/')[-1]:32s} fps={fps:.2f} n={len(d)+1} medianDiff={np.median(d):.2f} dupFrac={dup:.3f} "
          f"comb={np.median(comb):.3f} pattern={pattern}")
