#!/usr/bin/env python3
"""Locate frame-fixed graphics in provisional (unmasked) clips.
For every 1 s window (stride 5) with a moving camera, mark pixels that are temporally static and
textured; accumulate per clip. Output per clip: full frame (mid-clip) with candidate pixels in red,
plus first and last frame, tiled into composites for visual review.
Usage: python -I find_overlays.py <prov_dir> <tags comma> <out_dir>
"""
import json, sys
from pathlib import Path
import cv2, numpy as np
from scipy import ndimage

W, H = 640, 360
def read_all(p):
    cap = cv2.VideoCapture(str(p)); fr = []; col = []
    while True:
        ok, f = cap.read()
        if not ok: break
        s = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        col.append(s); fr.append(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32))
    return np.stack(fr), col

def main():
    prov = Path(sys.argv[1]); tags = sys.argv[2].split(','); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    tiles = []; info = {}
    for t in tags:
        fr, col = read_all(prov / f"{t}.mp4"); n = len(fr)
        acc = np.zeros((H, W), np.int32); nw = 0
        for s in range(0, max(1, n - 25 + 1), 5):
            win = fr[s:s+25]; sd = win.std(0)
            if np.median(sd) < 1.5: continue
            nw += 1
            mean = win.mean(0)
            g = np.hypot(cv2.Sobel(mean, cv2.CV_32F, 1, 0), cv2.Sobel(mean, cv2.CV_32F, 0, 1))
            c = (sd < 2.0) & (g > 40)
            c = ndimage.binary_opening(ndimage.binary_closing(c, np.ones((3,3))), np.ones((2,2)))
            acc += c
        mid = col[n//2].copy()
        hot = acc >= 1
        lab, k = ndimage.label(ndimage.binary_dilation(hot, np.ones((5,5))))
        boxes = []
        for i, sl in enumerate(ndimage.find_objects(lab)):
            area = int((lab[sl] == i+1).sum())
            if area >= 80:
                boxes.append([int(sl[1].start*2), int(sl[0].start*2), int(sl[1].stop*2), int(sl[0].stop*2), area, int(acc[sl].max())])
        info[t] = dict(frames=n, moving_windows=nw, boxes_1280=boxes)
        vis = mid.copy(); vis[hot] = (0, 0, 255)
        for b in boxes:
            cv2.rectangle(vis, (b[0]//2, b[1]//2), (b[2]//2, b[3]//2), (0, 255, 255), 1)
        cv2.putText(vis, f"{t} mw={nw}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
        row = np.concatenate([col[0], vis, col[-1]], 1)
        tiles.append(cv2.resize(row, None, fx=0.5, fy=0.5))
        print(t, info[t], flush=True)
    for i in range(0, len(tiles), 6):
        cv2.imwrite(str(out / f"ovl_{i//6:02d}.jpg"), np.concatenate(tiles[i:i+6], 0), [cv2.IMWRITE_JPEG_QUALITY, 85])
    (out / "ovl.json").write_text(json.dumps(info, indent=1))
main()
