#!/usr/bin/env python3
"""Build a clip spec from a plan (id -> [label, colour, live, replays]) and an optional
overrides file (id -> {"segments": [...]} or per-segment mask lists).
Usage: make_spec.py <plan.json> <overrides.json|-> <out_spec.json>"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
plan = json.loads(Path(sys.argv[1]).read_text())
ov = json.loads(Path(sys.argv[2]).read_text()) if sys.argv[2] != "-" else {}
cw = json.loads((ROOT / "work" / "cand_windows.json").read_text())
meta = json.loads((ROOT / "work" / "plan" / "meta.json").read_text())
spec = []
for tid, val in plan.items():
    if tid.startswith("_"):
        continue
    label, colour, live, reps = val
    segs = [dict(a=live[0], b=live[1], kind="live", auto=True, banner=True)]
    segs += [dict(a=r[0], b=r[1], kind="replay", auto=True, banner=False) for r in reps]
    o = ov.get(tid, {})
    if "segments" in o:
        segs = o["segments"]
    for si, extra in o.get("masks", {}).items():
        for k, v in extra.items():
            segs[int(si)].setdefault(k, []).extend(v) if isinstance(v, list) else segs[int(si)].__setitem__(k, v)
    m = meta[tid]
    anchors = dict(code_w=m["country_white"], names_w=[t for t in m["white"].split() if t.isupper() and len(t) >= 4])
    spec.append(dict(clip=tid, id=tid, video=cw[tid]["v"], label=label, colour=colour, anchors=anchors, segments=segs))
Path(sys.argv[3]).write_text(json.dumps(spec, indent=1))
print(len(spec), "clips")
