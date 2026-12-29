"""Check GT tracks for gaps and possible fragment pairs straddling the counting line.
usage: python -I check_fragments.py <gt_json> <annot_loc_dir> <clip> [...]"""
import json, os, sys
gj, adir = sys.argv[1:3]
g = json.load(open(gj))
for clip in sys.argv[3:]:
    v = g[clip]; W = v["W"]; L = W / 2; x0c = W // 2 - 160
    tr = v["tracks"]
    # gaps inside tracks
    gaps = []
    rows = {}
    for l in open(os.path.join(adir, clip, "gt.txt")):
        p = l.split(","); rows.setdefault(int(p[1]), []).append(int(p[0]))
    for tid, fr in rows.items():
        fr.sort(); mg = max([b - a for a, b in zip(fr, fr[1:])] or [1])
        if mg > 1: gaps.append((tid, mg))
    # fragment pairs: A ends right of line (not at clip end), B starts left of line within 25 frames, similar y
    pairs = []
    for a in tr:
        if a["f1"] >= v["nf"]: continue
        for b in tr:
            if b is a or not (0 < b["f0"] - a["f1"] <= 25): continue
            if abs(b["y0"] - a["y1"]) > 25: continue
            if (a["x1"] - L) * (b["x0"] - L) < 0:
                pairs.append((a["tid"], a["x1"], a["f1"], b["tid"], b["x0"], b["f0"]))
    left = [t for t in tr if t["x1"] < t["x0"]]
    m_left = min(min(abs(t["x0"] - L), abs(t["x1"] - L)) for t in left)
    edge = [(t["tid"], t["f0"], t["x0"], t["f1"], t["x1"], t["dir"]) for t in tr if t["f0"] == 1 or t["f1"] == v["nf"]]
    print(clip[-30:], "L", v["left"], "R", v["right"], "min margin (leftward tracks, half px)", round(m_left, 1),
          "| gaps", gaps, "| straddling fragment pairs", pairs)
    print("   clip-edge tracks (tid,f0,x0,f1,x1,dir) line=", L, edge)
