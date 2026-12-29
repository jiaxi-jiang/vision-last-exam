#!/usr/bin/env python3
"""Review sheet: scoreboard detections on chosen frames. Args: <out.jpg> <video|t|label>..."""
import subprocess, sys, tempfile
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_detect
R = Path(__file__).resolve().parents[1] / "data_raw"
tiles = []
with tempfile.TemporaryDirectory() as td:
    for k, spec in enumerate(sys.argv[2:]):
        v, t, lab = spec.split("|")
        fp = Path(td) / f"{k}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", str(R / v / f"{v}.mp4"), "-frames:v", "1", "-y", str(fp)], check=True)
        f = cv2.imread(str(fp))
        for b in sb_detect.detect(f):
            b = [int(round(u)) for u in b]
            cv2.rectangle(f, (b[0], b[1]), (b[2], b[3]), (0, 0, 255), 6)
        f = cv2.resize(f, (480, 270))
        cv2.putText(f, f"{lab} {t}", (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(f)
while len(tiles) % 4:
    tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(tiles[r:r + 4], 1) for r in range(0, len(tiles), 4)], 0))
