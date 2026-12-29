#!/usr/bin/env python3
"""Provisional (review) clips: window = [start-PRE, end+POST] around the FineGym element (vault: from
1.2 s before stage-2 start), 1280x720, no masks yet; plus a centre-crop review sheet per clip.

Usage: python -I prov_clips.py <work_dir> <raw_root> <selection.json> <out_dir>
"""
import json
import subprocess
import sys
from pathlib import Path

work, raw, sel_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
here = Path(__file__).resolve().parent
idx = {1: json.load(open(work / "sheets/cands/index.json")), 2: json.load(open(work / "sheets/cands2/index.json")),
       3: json.load(open(work / "sheets/cands3/index.json"))}
cands = {1: json.load(open(work / "candidates.json")), 2: json.load(open(work / "candidates2.json")),
         3: json.load(open(work / "candidates3.json"))}
rawdir = {1: raw / "cands", 2: raw / "cands2", 3: raw / "cands3"}
out.mkdir(parents=True, exist_ok=True)
rows = []
for tag, b, i in json.load(open(sel_path)):
    r, c = idx[b][i], cands[b][i]
    sec0 = float(r["file"].rsplit("_", 1)[1].rsplit("-", 1)[0])
    if c["stages"] == 3:
        a0 = c["stage_times"][1][0] - 1.2
    else:
        a0 = c["abs_t0"] - 1.0
    a1 = c["abs_t1"] + 0.4
    t0, t1 = a0 - sec0, a1 - sec0
    dst = out / f"{tag}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t0):.3f}", "-i", str(rawdir[b] / r["file"]), "-t",
                    f"{t1 - max(0, t0):.3f}", "-an", "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-crf", "20",
                    "-preset", "veryfast", str(dst)], check=True)
    every = 2 if c["fps"] < 40 else 4
    subprocess.run(["/opt/anaconda3/bin/python", "-I", str(here / "sheet.py"), str(dst), str(out / f"{tag}.jpg"), "0",
                    f"{t1 - t0:.2f}", str(every), "10", "192", "0.15,0.0,0.85,0.95"], check=True, capture_output=True)
    rows.append(dict(tag=tag, batch=b, i=i, vid=c["vid"], clabel=c["clabel"], name=c["name"], fps=c["fps"],
                     src_file=r["file"], file_t0=round(t0, 3), file_t1=round(t1, 3), abs_t0=round(a0, 3), abs_t1=round(a1, 3),
                     event_key=c["event_key"], seg_key=c["seg_key"]))
    print(tag, c["clabel"], c["name"][:55], c["vid"], f"{t1 - t0:.2f}s")
json.dump(rows, open(out / "prov_index.json", "w"), indent=0)
