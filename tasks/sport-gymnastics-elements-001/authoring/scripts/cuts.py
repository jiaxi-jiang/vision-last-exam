#!/usr/bin/env python3
"""Shot-cut detection on provisional clips: per consecutive frame pair, HSV-histogram correlation and
mean abs diff at 160x90. Prints frames whose histogram correlation < 0.6 or diff jump is extreme.
Usage: cuts.py <prov_dir> <tags,...> <out_json>"""
import sys, json, cv2, numpy as np
from pathlib import Path
prov = Path(sys.argv[1]); tags = sys.argv[2].split(','); res = {}
for t in tags:
    cap = cv2.VideoCapture(str(prov / f"{t}.mp4")); prev = None; ph = None; i = 0; rows = []
    while True:
        ok, f = cap.read()
        if not ok: break
        s = cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA)
        h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 1], None, [30, 16], [0, 180, 0, 256]); cv2.normalize(h, h)
        if prev is not None:
            c = cv2.compareHist(ph, h, cv2.HISTCMP_CORREL); d = float(np.abs(s.astype(float) - prev).mean())
            rows.append((i, round(float(c), 3), round(d, 1)))
        prev = s.astype(float); ph = h; i += 1
    d = np.array([r[2] for r in rows]); med = float(np.median(d)) if len(d) else 0
    cuts = [r for r in rows if r[1] < 0.6 or (r[2] > 6 * med + 15)]
    res[t] = dict(n=i, cuts=cuts)
    print(t, i, cuts)
Path(sys.argv[3]).write_text(json.dumps(res, indent=1))
