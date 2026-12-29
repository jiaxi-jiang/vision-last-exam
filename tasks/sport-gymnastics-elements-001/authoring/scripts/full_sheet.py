#!/usr/bin/env python3
"""Full-frame review sheet: full_sheet.py <video> <out.jpg> <every> [cols] [tile_w]"""
import sys, cv2, numpy as np
v, out, every = sys.argv[1], sys.argv[2], int(sys.argv[3])
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 5; tw = int(sys.argv[5]) if len(sys.argv) > 5 else 384
cap = cv2.VideoCapture(v); i = 0; tiles = []
while True:
    ok, f = cap.read()
    if not ok: break
    if i % every == 0:
        t = cv2.resize(f, (tw, int(tw * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.putText(t, f"f{i}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        tiles.append(t)
    i += 1
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
rows = [np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)]
cv2.imwrite(out, np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 82])
