#!/usr/bin/env python3
"""Build the final clip spec from plan_v2 (id -> [label, colour, [[a, b, kind], ...]]) plus the
manual masks placed by eye on gridded source frames (scripts/gridframes.py, banner_sheet.py).
Usage: make_spec_v2.py <plan_v2.json> <out_spec.json>"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

# dropped after frame-by-frame review (see authoring/PROVENANCE.md): A12 board behind the athletes;
# Z05, D07, Z15, P07, L12 technique not decidable from the usable footage; Z14, A11, A01 decisive action not visible
DROP = {"A12", "Z05", "D07", "Z15", "P07", "L12", "Z14", "A11", "A01"}
DROP_SEG = {"D13": [0]}   # live shot: masks over the athletes during the throw
TRIM = {("L08", 1): (None, 239.40)}   # replay: a scoreboard enters at the right edge from 239.48

BAR, DISC = [72, 548, 820, 688], [72, 548, 205, 688]   # name banner / its flag disc (720p)
# live-shot name banner: (bar visible until, disc visible until); start = segment start
BANNER = {"D06": (None, 137.78), "D08": (193.80, 194.10), "Z14": (None, 303.78), "A01": (None, 14.28),
          "H03": (61.68, 61.98), "L12": (331.48, 331.78), "T01": (None, 14.18), "Z05": (140.38, 140.68),
          "P08": (227.30, 227.60), "D14": (None, 413.50), "D07": (161.00, 161.60), "L08": (224.58, 224.88),
          "Q08": (None, 234.58), "H14": (None, 364.38), "T07": (None, 206.58), "B25": (871.00, 871.40),
          "B19": (708.18, 708.48), "A04": (None, 112.80)}
# keyed boxes [t, x0, y0, x1, y1] (linear between keys) for boards the detector missed
KEYED = {
    ("A09", 0): [[[303.56, 1030, 285, 1280, 518], [304.30, 1000, 285, 1280, 518], [305.00, 975, 258, 1280, 505],
                  [305.40, 985, 205, 1280, 450], [305.88, 1000, 148, 1280, 398]]],
    ("D14", 1): [[[423.94, 222, 0, 458, 165], [424.80, 138, 0, 398, 148], [425.30, 40, 0, 330, 100],
                  [425.60, 0, 0, 262, 62], [425.90, 0, 0, 200, 30]]],
    ("Q08", 1): [[[251.72, 845, 405, 1118, 582], [252.50, 880, 405, 1158, 582], [253.20, 930, 398, 1208, 572],
                  [253.96, 1000, 330, 1280, 522]]],
    ("H03", 0): [[[62.10, 1255, 280, 1280, 480], [62.30, 1245, 280, 1280, 475], [62.60, 1230, 270, 1280, 465],
                  [63.00, 1210, 250, 1280, 445], [63.60, 1200, 210, 1280, 405]]],
    ("Z13", 0): [[[290.60, 1260, 200, 1280, 325], [291.00, 1215, 200, 1280, 325], [291.20, 1175, 200, 1280, 325],
                  [291.50, 1145, 200, 1280, 325], [291.80, 1120, 200, 1280, 325], [292.08, 1100, 200, 1280, 325]]],
    ("P08", 0): [[[227.00, 1160, 295, 1280, 400], [227.10, 1160, 295, 1280, 400], [227.80, 928, 292, 1105, 392],
                  [228.68, 790, 292, 968, 388], [229.60, 840, 292, 1012, 388], [230.30, 968, 278, 1138, 365],
                  [230.56, 990, 278, 1160, 365]]],
    ("A11", 1): [[[366.06, 665, 40, 805, 142], [366.50, 695, 12, 835, 108], [366.98, 680, 0, 822, 72],
                  [367.20, 660, 0, 795, 48], [367.36, 665, 0, 800, 28], [367.44, 665, 0, 800, 10]]],
    ("A04", 1): [[[118.00, 985, 200, 1172, 310], [118.24, 995, 195, 1195, 308], [118.48, 1015, 185, 1220, 302],
                  [118.72, 1030, 165, 1235, 298], [119.20, 1035, 168, 1240, 292], [119.28, 1050, 170, 1250, 292],
                  [119.36, 1072, 170, 1280, 290], [119.44, 1100, 165, 1280, 285], [119.52, 1140, 160, 1280, 282],
                  [119.60, 1178, 145, 1280, 260], [119.68, 1207, 118, 1280, 232], [119.76, 1243, 95, 1280, 210],
                  [119.84, 1270, 80, 1280, 200]]],
}
# LK-tracked boxes and fixed boxes for further boards
TRACKED = {("P08", 0): [dict(t=228.68, box=[790, 292, 968, 388], t0=227.8, t1=230.56)]}
STATIC = {("P08", 1): [[236.86, 238.0, 1195, 425, 1280, 590]]}

plan = json.loads(Path(sys.argv[1]).read_text())
cw = json.loads((ROOT / "work" / "cand_windows.json").read_text())
meta = json.loads((ROOT / "work" / "plan" / "meta.json").read_text())
spec = []
for tid, val in plan.items():
    if tid.startswith("_") or tid in DROP:
        continue
    label, colour, segs_in = val
    segs = []
    for si, (a, b, kind) in enumerate(segs_in):
        if si in DROP_SEG.get(tid, []):
            continue
        ta, tb = TRIM.get((tid, si), (None, None))
        a, b = ta or a, tb or b
        s = dict(a=a, b=b, kind=kind, auto=True, src_index=si)
        if kind == "live" and tid in BANNER:
            bar, disc = BANNER[tid]
            st = []
            if bar:
                st.append([a, bar] + BAR)
            st.append([a, disc] + DISC)
            s["static"] = st
        if (tid, si) in STATIC:
            s["static"] = s.get("static", []) + STATIC[(tid, si)]
        if (tid, si) in TRACKED:
            s["tracked"] = TRACKED[(tid, si)]
        if (tid, si) in KEYED:
            s["keyed"] = KEYED[(tid, si)]
        segs.append(s)
    m = meta[tid]
    anchors = dict(code_w=m["country_white"], names_w=[t for t in m["white"].split() if t.isupper() and len(t) >= 4])
    spec.append(dict(clip=tid, id=tid, video=cw[tid]["v"], label=label, colour=colour, anchors=anchors, segments=segs))
Path(sys.argv[2]).write_text(json.dumps(spec, indent=1))
print(len(spec), "clips", sum(s["b"] - s["a"] for c in spec for s in c["segments"]), "s")
