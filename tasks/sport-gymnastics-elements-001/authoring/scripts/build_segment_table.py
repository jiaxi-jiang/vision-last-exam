#!/usr/bin/env python3
"""Join FineGym v1.1 temporal annotations with gym288 element labels and YouTube availability.

Usage: python -I build_segment_table.py <finegym_ann_dir> <avail.tsv> <out.json>
Output: list of segments {vid, event_key, event_type, seg_key, abs_t0, abs_t1, stages, clabel, glabel,
name, split, height, fps, duration, channel, title, upload_date}
"""
import json
import re
import sys
from pathlib import Path

ann_dir = Path(sys.argv[1])
ann = json.loads((ann_dir / "finegym_annotation_info_v1.1.json").read_text())
cats = {}
for line in (ann_dir / "gym288_categories.txt").read_text().splitlines():
    m = re.match(r"Clabel:\s*(\d+); set:\s*(\d+); Glabel:\s*(\d+); (.*)", line)
    if m:
        cats[int(m.group(1))] = dict(set=int(m.group(2)), glabel=int(m.group(3)), name=m.group(4).strip())
avail = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    f = line.split("\t")
    if len(f) >= 8 and f[1] != "DEAD":
        avail[f[0]] = dict(duration=float(f[1]), height=int(float(f[2])), fps=float(f[3]), upload_date=f[4],
                           channel=f[5], title=f[7])
rows = []
for split, fn in (("train", "gym288_train_element_v1.1.txt"), ("val", "gym288_val_element.txt")):
    for line in (ann_dir / fn).read_text().splitlines():
        key, lab = line.split()
        m = re.match(r"(.{11})_(E_\d{6}_\d{6})_(A_\d{4}_\d{4})$", key)
        vid, ek, sk = m.groups()
        ev = ann[vid][ek]
        seg = ev["segments"][sk]
        e0 = ev["timestamps"][0][0]
        t0 = e0 + seg["timestamps"][0][0]
        t1 = e0 + seg["timestamps"][-1][1]
        c = cats[int(lab)]
        r = dict(vid=vid, event_key=ek, event_type=ev["event"], seg_key=sk, abs_t0=round(t0, 3), abs_t1=round(t1, 3),
                 event_t0=e0, event_t1=ev["timestamps"][0][1], stages=seg["stages"],
                 stage_times=[[round(e0 + a, 3), round(e0 + b, 3)] for a, b in seg["timestamps"]],
                 clabel=int(lab), glabel=c["glabel"], set=c["set"], name=c["name"], split=split)
        r.update(avail.get(vid, dict(height=0)))
        rows.append(r)
Path(sys.argv[3]).write_text(json.dumps(rows))
print(len(rows), "segments;", sum(1 for r in rows if r["height"]), "on available videos")
