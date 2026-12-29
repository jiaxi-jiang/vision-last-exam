"""Survey CFC clips: CFC-convention counts per clip.

usage: python -I survey_clips.py <annot_root> <metadata_root> <out_csv>
"""
import csv
import json
import math
import os
import sys
from collections import defaultdict


def load_gt(path):
    tracks = defaultdict(list)
    with open(path) as f:
        for line in f:
            p = [float(v) for v in line.strip().split(",")[:6]]
            if len(p) < 6:
                continue
            fr, tid, l, t, w, h = p
            tracks[int(tid)].append((int(fr), l, t, w, h))
    for k in tracks:
        tracks[k].sort()
    return tracks


def cfc_count(tracks, W, H, filter_dist=0.05):
    right = left = 0
    for tr in tracks.values():
        s, e = tr[0], tr[-1]
        x0 = ((s[1] - 1) / W) + s[3] / W / 2
        x1 = ((e[1] - 1) / W) + e[3] / W / 2
        y0 = ((s[2] - 1) / H) + s[4] / H / 2
        y1 = ((e[2] - 1) / H) + e[4] / H / 2
        if math.hypot(x1 - x0, y1 - y0) < filter_dist:
            continue
        if x0 < 0.5 and x1 >= 0.5:
            right += 1
        elif x0 >= 0.5 and x1 < 0.5:
            left += 1
    return right, left


def main():
    annot_root, meta_root, out_csv = sys.argv[1:4]
    rows = []
    for mf in sorted(os.listdir(meta_root)):
        if not mf.endswith(".json"):
            continue
        loc = mf[:-5]
        meta = json.load(open(os.path.join(meta_root, mf)))
        for c in meta:
            gtp = os.path.join(annot_root, loc, c["clip_name"], "gt.txt")
            if not os.path.exists(gtp):
                continue
            tr = load_gt(gtp)
            r, l = cfc_count(tr, c["width"], c["height"])
            frames = set()
            maxconc = defaultdict(int)
            for t in tr.values():
                for d in t:
                    maxconc[d[0]] += 1
            rows.append(dict(loc=loc, clip=c["clip_name"], nf=c["num_frames"], fps=c["framerate"],
                             W=c["width"], H=c["height"], up=c.get("upstream_direction", ""),
                             ntracks=len(tr), right=r, left=l, total=r + l,
                             maxconc=max(maxconc.values()) if maxconc else 0))
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "clips")


if __name__ == "__main__":
    main()
