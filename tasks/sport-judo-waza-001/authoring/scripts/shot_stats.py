#!/usr/bin/env python3
"""Per-frame sharpness (Laplacian variance) and frame difference at reduced resolution.
Usage: python -I shot_stats.py <video> <out.json>
"""
import json
import sys

import cv2
import numpy as np


def main():
    cap = cv2.VideoCapture(sys.argv[1])
    fps = cap.get(cv2.CAP_PROP_FPS)
    prev, rows, i = None, [], 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        lap = float(cv2.Laplacian(g, cv2.CV_32F).var())
        d = float(np.abs(g.astype(np.int16) - prev).mean()) if prev is not None else 0.0
        h = cv2.calcHist([g], [0], None, [32], [0, 256]).ravel()
        h /= h.sum() + 1e-9
        rows.append([i, round(lap, 1), round(d, 2), h.tolist()])
        prev = g.astype(np.int16)
        i += 1
    # histogram distance to previous frame (cut detector)
    out = []
    for k, r in enumerate(rows):
        hd = 0.0 if k == 0 else float(0.5 * np.abs(np.array(r[3]) - np.array(rows[k - 1][3])).sum())
        out.append([r[0], r[1], r[2], round(hd, 3)])
    json.dump(dict(fps=fps, rows=out), open(sys.argv[2], "w"))
    print(sys.argv[2], len(out))


if __name__ == "__main__":
    main()
