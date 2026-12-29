#!/usr/bin/env python3
"""Contact sheet of every final clip (what the solver sees), for ground-truth and mask review.
Usage: python -I element_sheets.py <clips_dir> <gt.json> <vocabulary.json> <out_dir> [every=2] [tile_w=256] [cols=8]
Each tile is labelled with its frame index; the header gives clip, fps and the GT element name.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

clips, gt_p, voc_p, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
every = int(sys.argv[5]) if len(sys.argv) > 5 else 2
tw = int(sys.argv[6]) if len(sys.argv) > 6 else 256
cols = int(sys.argv[7]) if len(sys.argv) > 7 else 8
gt = json.loads(gt_p.read_text())["clips"]
name = {e["code"]: e["element"] for e in json.loads(voc_p.read_text())}
out.mkdir(parents=True, exist_ok=True)
for cid in sorted(gt):
    cap = cv2.VideoCapture(str(clips / f"{cid}.mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS)
    tiles, i = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % every == 0:
            t = cv2.resize(f, (tw, round(tw * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
            cv2.putText(t, f"f{i}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        i += 1
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    grid = np.concatenate([np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)], 0)
    head = np.zeros((26, grid.shape[1], 3), np.uint8)
    txt = f"{cid}  {fps:.0f} fps  {i} frames  GT {gt[cid]}: {name[gt[cid]]}"
    cv2.putText(head, txt, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(out / f"{cid}.jpg"), np.concatenate([head, grid], 0), [cv2.IMWRITE_JPEG_QUALITY, 55])
    print(cid, i, "frames", flush=True)
