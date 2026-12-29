#!/usr/bin/env python3
"""Detect the IJF scoreboard graphic that is shown on the perimeter LED boards (in-scene, moves
with the camera). The board has a fixed design at every IJF event: a near-white row (white
athlete: name, flag, country code, score) above a saturated blue row (blue athlete) and a dark
band (round, weight class, clock) below. The saturated scoreboard blue (OpenCV HSV H 105-125,
S > 215, V > 140) is far more saturated than a blue judogi in the arena light, so the blue row is
found by colour (a component with a straight top or bottom edge and a much less saturated
row above it), then the block is extended up by 1.25 row heights, down by 1.05 row heights
(round, weight class, clock) and sideways by 1.5 (left: rank badges, flags) and 0.5 row heights.

detect(bgr) -> list of [x0, y0, x1, y1] boxes in the coordinates of the input frame.
CLI (review): sb_detect.py <video> <t0> <t1> <every_s> <out.jpg>
"""
import sys

import cv2
import numpy as np

W = 480  # analysis width


def detect(bgr, smin=215, vmin=140):
    h0, w0 = bgr.shape[:2]
    s = W / w0
    small = cv2.resize(bgr, (W, int(round(h0 * s))), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 105) & (hsv[..., 0] <= 125) & (hsv[..., 1] > smin) & (hsv[..., 2] > vmin)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 120 or h < 6:
            continue
        asp = w / h
        fill = a / float(w * h)
        if not (1.6 <= asp <= 9.0) or fill < 0.55:
            continue
        # the board row is a rectangle: its top or bottom edge is straight (occluding athletes
        # break at most one of them), and the row above it (white athlete) is far less saturated
        comp = lab[y:y + h, x:x + w] == i
        cols = comp.any(0)
        top = np.argmax(comp, 0)[cols]
        bot = (h - 1 - np.argmax(comp[::-1], 0))[cols]
        tol = max(1.0, 0.15 * h)
        tf = float((np.abs(top - np.median(top)) <= tol).mean())
        bf = float((np.abs(bot - np.median(bot)) <= tol).mean())
        above = hsv[max(0, y - h):y, x:x + w, 1]
        ds = float(above.mean()) - float(hsv[y:y + h, x:x + w, 1][comp].mean()) if above.size else 0.0
        if max(tf, bf) < 0.92 or ds > -75:
            continue
        y0 = y - 1.25 * h
        y1 = y + h + 1.05 * h
        x0 = x - 0.04 * w - 1.5 * h
        x1 = x + w + 0.04 * w + 0.5 * h
        out.append([x0 / s, y0 / s, x1 / s, y1 / s])
    return out


if __name__ == "__main__":
    import subprocess
    import tempfile
    from pathlib import Path
    v, t0, t1, ev, outp = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    tiles = []
    t = t0
    with tempfile.TemporaryDirectory() as td:
        while t <= t1:
            fp = Path(td) / f"{t:.2f}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-y", str(fp)], check=True)
            f = cv2.imread(str(fp))
            if f is not None:
                for b in detect(f):
                    b = [int(round(u)) for u in b]
                    cv2.rectangle(f, (b[0], b[1]), (b[2], b[3]), (0, 0, 255), 6)
                f = cv2.resize(f, (384, 216))
                cv2.putText(f, f"{t:.1f}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                tiles.append(f)
            t += ev
    while len(tiles) % 5:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(outp, np.concatenate([np.concatenate(tiles[r:r + 5], 1) for r in range(0, len(tiles), 5)], 0))
