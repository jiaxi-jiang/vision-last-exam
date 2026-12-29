#!/usr/bin/env python3
"""Grid of the first frame (t0) and a frame 1 s later for each accepted bout, labelled with the
video id, the official winner and kimarite, so the winner's side at the clip start can be read off.
Usage: python -I start_frames.py <review_log.jsonl> <raw_root> <out.jpg> <info.json>"""
import json
import sys

import cv2
import numpy as np

log = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
acc = {}
for e in log:
    if e["decision"] == "accept":
        acc[e["id"]] = e
info = json.load(open(sys.argv[4]))
tiles = []
for vid, e in acc.items():
    cap = cv2.VideoCapture(f"{sys.argv[2]}/yt_{vid}/{vid}.mp4")
    fps = cap.get(cv2.CAP_PROP_FPS)
    row = []
    for dt in (0.0, 1.0):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round((e["t0"] + dt) * fps)))
        ok, fr = cap.read()
        fr = cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA)
        row.append(fr)
    im = np.hstack(row)
    lab = f"{vid} t0={e['t0']} {info.get(vid, '')}"
    cv2.rectangle(im, (0, 0), (960, 16), (0, 0, 0), -1)
    cv2.putText(im, lab, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
    tiles.append(im)
cols = 2
rows = (len(tiles) + cols - 1) // cols
g = np.zeros((rows * 270, cols * 960, 3), np.uint8)
for k, t in enumerate(tiles):
    r, c = divmod(k, cols)
    g[r * 270:(r + 1) * 270, c * 960:(c + 1) * 960] = t
cv2.imwrite(sys.argv[3], g, [cv2.IMWRITE_JPEG_QUALITY, 80])
print(len(tiles), g.shape)
