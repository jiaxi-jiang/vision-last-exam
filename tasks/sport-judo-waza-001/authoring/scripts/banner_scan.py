#!/usr/bin/env python3
"""Find athlete-name banners (flag disc + name bar, bottom-left) in an IJF compilation.
Samples frames at `step` frames; scores a white ring at the flag-disc position.
Usage: python -I banner_scan.py <video> <out.json> [step]
"""
import json
import sys

import cv2
import numpy as np


def main():
    video, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    s = W / 1920.0
    cx, cy = 218 * s, 912 * s
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.hypot(xx - cx, yy - cy)
    ring = (rr > 78 * s) & (rr < 86 * s)
    outer = (rr > 92 * s) & (rr < 100 * s)
    res, i = [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            _, fr = cap.retrieve()
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
            sat = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
            r_m, r_sd, r_sat = g[ring].mean(), g[ring].std(), sat[ring].mean()
            res.append([i, round(i / fps, 2), round(float(r_m), 1), round(float(r_sd), 1), round(float(r_sat), 1),
                        round(float(g[outer].mean()), 1)])
        i += 1
    json.dump(dict(fps=fps, rows=res), open(out, "w"))
    print(out, len(res))


if __name__ == "__main__":
    main()
