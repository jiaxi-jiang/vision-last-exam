#!/usr/bin/env python3
"""Write vocabulary.json and clip_spec.json for the gymnastics element task.
Usage: make_spec.py <finegym_ann_dir> <prov_index.json> <task_dir>
Windows are in frames of the provisional 1280x720 review clips (work/prov/<tag>.mp4, cut from the
1080p sections at [file_t0, file_t1] with ffmpeg -ss); a..b inclusive.
"""
import json, random, re, sys
from pathlib import Path

ann, prov_idx, task = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SETS = {1: ("VT", "vault"), 23: ("FX", "floor: salto sideward / aerial"), 24: ("FX", "floor: salto forward family"),
        25: ("FX", "floor: salto backward family"), 33: ("BB", "beam: flight/salto element landing on the beam"),
        34: ("BB", "beam: handspring-type flight element on the beam"), 35: ("BB", "beam: dismount"),
        41: ("UB", "bars: circle element on a bar"), 42: ("UB", "bars: flight element from and to the high bar"),
        44: ("UB", "bars: dismount")}
APP = {"VT": "vault", "FX": "floor exercise", "BB": "balance beam", "UB": "uneven bars"}
rows = []
for l in (ann / "gym288_categories.txt").read_text().splitlines():
    m = re.match(r"Clabel:\s*(\d+);\s*set:\s*(\d+);\s*Glabel:\s*(\d+);\s*\((\w+)\)\s*(.*)", l.strip())
    if m and int(m.group(2)) in SETS:
        rows.append((int(m.group(1)), int(m.group(2)), m.group(5).strip()))
vocab, c2code, cnt = [], {}, {}
for cl, st, name in sorted(rows):
    p, grp = SETS[st]
    cnt[p] = cnt.get(p, 0) + 1
    code = f"{p}{cnt[p]:02d}"
    c2code[cl] = code
    vocab.append(dict(code=code, apparatus=APP[p], group=grp, element=re.sub(r"\s+", " ", name)))

BG17 = [[1120, 0, 160, 66]]        # British Gymnastics bug, 2017 AA stream (AZ4wWG6Rcak)
BG17F = [[1040, 20, 200, 85]]      # British Gymnastics bug, 2017 apparatus finals stream (YesOPAkCA40)
RU19 = [[1170, 30, 75, 105]]       # federation logo bug, Russian 2019 streams (MDx..., P31H...)
# tag: (a, b, static masks, tracked boxes [(ref_frame, [x, y, w, h])])
SEL = {
 "V1b": (16, 124, RU19, []), "V2": (10, 104, [], []), "V3": (10, 100, [], []), "V5": (20, 108, [], []),
 "V6": (12, 112, [], []), "V7": (10, 112, [], []), "V9": (14, 98, [], []), "V10": (8, 100, [], []),
 "V11": (0, 90, [], [(76, [995, 460, 145, 100])]),
 "V12": (5, 100, [], []), "V13": (14, 104, BG17, []),
 "F1b": (0, 42, BG17, []), "F2": (0, 64, [], []), "F3": (0, 50, [], []), "F3b": (0, 84, [], []),
 "F4": (0, 68, [], []), "F5c": (0, 90, [], []), "F7b": (0, 64, [], []), "F8": (0, 72, [], []),
 "F9": (0, 76, [], [(64, [170, 396, 115, 78])]), "F10": (0, 43, [], []), "F12": (0, 64, [], []),
 "B1": (0, 76, [], []),
 "B2": (0, 76, [], [(0, [965, 445, 170, 140]), (40, [1130, 410, 90, 60])]),
 "B3": (0, 76, [], [(4, [805, 390, 130, 80]), (4, [1000, 360, 130, 100])]),
 "B4": (0, 66, BG17, []),
 "B5": (0, 84, [], [(0, [830, 330, 140, 115]), (0, [1070, 285, 145, 115])]),
 "B6": (0, 60, [], []), "B7": (0, 57, RU19, []), "B8": (0, 39, [], []),
 "B10": (0, 50, [], [(0, [645, 380, 165, 130]), (0, [885, 340, 140, 115])]),
 "B11": (0, 53, [], [(0, [640, 400, 165, 110]), (0, [875, 375, 130, 105])]),
 "U1b": (0, 90, [], []), "U2b": (0, 80, BG17, []), "U3": (0, 84, [], []), "U4": (0, 80, [], []),
 "U5": (0, 84, [], []), "U7": (0, 83, [], []), "U8": (0, 104, [], []), "U10": (0, 58, [], []),
 "U11": (0, 60, [], []), "U12": (0, 73, BG17F, []), "U13": (0, 69, [], []),
}
# keyframed boxes (fast whip pans where optical-flow tracking fails): [frame, x0, y0, x1, y1], linear in between
KEYED = {"V11": [
    [[0, 260, 435, 410, 565], [3, 180, 430, 340, 560], [6, 80, 420, 250, 560], [9, -10, 425, 160, 565], [12, -200, 425, -40, 565]],
    [[3, 1290, 380, 1480, 565], [6, 1200, 380, 1400, 565], [9, 995, 370, 1265, 560], [12, 800, 355, 1020, 555],
     [15, 610, 360, 820, 550], [18, 430, 370, 610, 550], [21, 250, 370, 430, 550], [24, 75, 385, 260, 560],
     [27, -15, 390, 75, 560], [30, -200, 390, -20, 560]]]}
idx = {r["tag"]: r for r in json.loads(prov_idx.read_text())}
tags = list(SEL)
random.Random(20261228).shuffle(tags)
clips = []
for k, t in enumerate(tags, 1):
    r = idx[t]; a, b, st, tr = SEL[t]
    clips.append(dict(clip=f"c{k:02d}", tag=t, apparatus=APP[t[0].replace("V", "VT").replace("F", "FX").replace("B", "BB").replace("U", "UB")[:2]],
                      code=c2code[r["clabel"]], clabel=r["clabel"], finegym_name=r["name"], video_id=r["vid"],
                      event_key=r["event_key"], seg_key=r["seg_key"], fps=r["fps"],
                      prov_abs_t0=r["abs_t0"], prov_abs_t1=r["abs_t1"], prov_file_t0=r["file_t0"], src_section=r["src_file"],
                      clip_abs_t0=round(r["abs_t0"] + a / r["fps"], 3), clip_abs_t1=round(r["abs_t0"] + (b + 1) / r["fps"], 3),
                      frame_a=a, frame_b=b, static_masks=st, tracked_boxes=[dict(ref=f, box=bx) for f, bx in tr],
                      keyframed_boxes=KEYED.get(t, [])))
(task / "environment/assets/vocabulary.json").write_text(json.dumps(vocab, indent=1, ensure_ascii=False) + "\n")
(task / "authoring/clip_spec.json").write_text(json.dumps(clips, indent=1) + "\n")
print(len(vocab), "codes;", len(clips), "clips")
for c in clips: print(c["clip"], c["tag"], c["apparatus"], c["code"], c["finegym_name"][:70])
