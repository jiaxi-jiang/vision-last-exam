"""Virtual-gate (y-t slice at the counting line) image of a delivered clip with GT crossings marked.

usage: python -I gate_view.py <mp4> <gt_json> <clip> <out_png> [halfwidth]
Left-moving GT crossings: red circle; right-moving: green; GT tracks that touch the line but
are not counted: yellow x.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_cv as B  # noqa: E402

mp4, gtj, clip, outp = sys.argv[1:5]
hw = int(sys.argv[5]) if len(sys.argv) > 5 else 2
st = B.load_mp4(mp4)
T, H, W = st.shape
med = np.median(st, 0)
fg = st - med[None]
cx = W // 2
sl = fg[:, :, cx - hw:cx + hw].mean(2)  # (T, H)
sl = ndi.gaussian_filter(sl, 0.7)
img = np.clip(sl.T * 4 + 30, 0, 255).astype(np.uint8)  # (H, T)
g = json.load(open(gtj))[clip]
x0 = g["W"] // 2 - 160
tr = {}
for l in open(os.path.join("data_raw/cfc_annot/annotations/nushagak", clip, "gt.txt")):
    p = [float(v) for v in l.split(",")[:6]]
    tr.setdefault(int(p[1]), []).append((int(p[0]) - 1, (p[2] - 1 + p[4] / 2) / 2 - x0, (p[3] - 1 + p[5] / 2) / 2 - 500))
dirs = {t["tid"]: t["dir"] for t in g["tracks"]}
S = 3
im = Image.fromarray(img).convert("RGB").resize((T * S, H * S), Image.NEAREST)
d = ImageDraw.Draw(im)
marks = []
for tid, pts in tr.items():
    pts.sort()
    for (t0, xa, ya), (t1, xb, yb) in zip(pts, pts[1:]):
        if (xa - W / 2) * (xb - W / 2) <= 0 and xa != xb:
            a = (W / 2 - xa) / (xb - xa)
            tc, yc = t0 + a * (t1 - t0), ya + a * (yb - ya)
            col = {"left": (255, 60, 60), "right": (60, 255, 60), "none": (255, 255, 0)}[dirs[tid]]
            d.ellipse([tc * S - 6, yc * S - 6, tc * S + 6, yc * S + 6], outline=col, width=2)
            d.text((tc * S + 7, yc * S - 6), str(tid), fill=col)
            marks.append((tid, round(tc, 1), round(yc, 1), dirs[tid]))
for t in range(0, T, 25):
    d.line([(t * S, 0), (t * S, 8)], fill=(0, 255, 255))
    d.text((t * S + 2, 10), str(t), fill=(0, 255, 255))
im.save(outp)
print(len(marks), "line touches;", sum(1 for m in marks if m[3] != "none"), "on counted tracks")
