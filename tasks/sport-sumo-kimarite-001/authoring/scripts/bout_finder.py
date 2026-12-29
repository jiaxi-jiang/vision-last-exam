#!/usr/bin/env python3
"""Locate the bout in a JSA single-bout video: split into shots at cuts, classify shots as the wide
ring view (lots of dohyo clay in the lower half), and render the last `span` seconds of the last
long wide shot at a 0.5 s step so the tachiai and the decisive moment can be read off.

Usage: python -I bout_finder.py <video> <out.jpg> [span=16] [tile=150] [cols=16]
Prints the shot list (start, end, clay fraction) and the chosen window.
"""
import sys

import cv2
import numpy as np

video, out = sys.argv[1], sys.argv[2]
span = float(sys.argv[3]) if len(sys.argv) > 3 else 22.0
tile = int(sys.argv[4]) if len(sys.argv) > 4 else 150
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 16

cap = cv2.VideoCapture(video)
fps = cap.get(cv2.CAP_PROP_FPS)
prev = ph = None
cuts, clay = [0], []
i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    s = cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32)
    h = cv2.calcHist([g.astype(np.uint8)], [0], None, [32], [0, 256]).ravel()
    h /= h.sum()
    hsv = cv2.cvtColor(s[50:80], cv2.COLOR_BGR2HSV)
    m = (hsv[..., 0] >= 8) & (hsv[..., 0] <= 25) & (hsv[..., 1] >= 30) & (hsv[..., 1] <= 140) & (hsv[..., 2] >= 90)
    clay.append(float(m.mean()))
    if prev is not None and np.abs(h - ph).sum() > 0.35 and np.abs(g - prev).mean() > 12:
        cuts.append(i)
    prev, ph = g, h
    i += 1
n = i
cuts.append(n)
# camera moves (zoom/pan to the winner) are not hard cuts, so also split shots on the clay fraction:
# per 0.5 s bin, wide view = clay fraction above 0.3
THR = float(sys.argv[6]) if len(sys.argv) > 6 else 0.6
binlen = max(1, int(round(fps / 2)))
bins = [float(np.mean(clay[k:k + binlen])) for k in range(0, n, binlen)]
print("clay/0.5s:", " ".join(f"{k*binlen/fps:.0f}:{v:.2f}" for k, v in enumerate(bins) if k % 2 == 0))
shots = []
cutset = set(cuts)
start = None
for k, v in enumerate(bins + [0.0]):
    fr0 = k * binlen
    hard = any(fr0 <= c < fr0 + binlen for c in cutset if 0 < c < n)
    if v > THR and start is None:
        start = fr0
    elif (v <= THR or hard) and start is not None:
        shots.append((start / fps, fr0 / fps, float(np.mean(clay[start:fr0]))))
        start = fr0 if (v > THR and hard) else None
for s in shots:
    print(f"  wide {s[0]:6.1f}-{s[1]:6.1f}  clay {s[2]:.2f}")
wide = [s for s in shots if s[1] - s[0] > 4]
if not wide:
    print("no wide shot found")
    sys.exit(1)
# the bout is in the last long wide shot that is followed by close-ups
long_ = [s for s in wide if s[1] - s[0] >= 8]
best = (long_ or wide)[-1]
t1 = min(best[1] + 5.0, n / fps - 0.2)
t0 = max(best[0], t1 - span)
print(f"window {t0:.1f}-{t1:.1f}")
tiles = []
t = t0
while t <= t1:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, fr = cap.read()
    if not ok:
        break
    H, W = fr.shape[:2]
    fr = fr[int(0.12 * H):int(0.95 * H), int(0.05 * W):int(0.95 * W)]
    fr = cv2.resize(fr, (tile, int(round(fr.shape[0] * tile / fr.shape[1]))), interpolation=cv2.INTER_AREA)
    lab = f"{t:.1f}"
    cv2.rectangle(fr, (0, 0), (len(lab) * 7 + 4, 12), (0, 0, 0), -1)
    cv2.putText(fr, lab, (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1, cv2.LINE_AA)
    tiles.append(fr)
    t += 0.5
th, tw = tiles[0].shape[:2]
rows = (len(tiles) + cols - 1) // cols
g = np.zeros((rows * th, cols * tw, 3), np.uint8)
for k, im in enumerate(tiles):
    r, c = divmod(k, cols)
    g[r * th:r * th + im.shape[0], c * tw:c * tw + im.shape[1]] = im
cv2.imwrite(out, g, [cv2.IMWRITE_JPEG_QUALITY, 85])
