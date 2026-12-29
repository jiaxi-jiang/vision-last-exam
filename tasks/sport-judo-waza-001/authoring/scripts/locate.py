#!/usr/bin/env python3
"""Print OCR word boxes (1280x720 coords) on a few frames of a source window, to place mask boxes.
Usage: locate.py <video_id> <t0> <t1> <n_frames>"""
import subprocess, sys, tempfile
from pathlib import Path
import cv2
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_clips import decode, ocr_words
R = Path(__file__).resolve().parents[1] / "data_raw"
v, t0, t1, n = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
fr = decode(R / v / f"{v}.mp4", t0, t1)
with tempfile.TemporaryDirectory() as td:
    for k in range(n):
        i = int(k * (len(fr) - 1) / max(1, n - 1))
        ws = [w for w in ocr_words(fr[i], td) if any(c.isalnum() for c in w[0]) and (w[0].isupper() or any(c.isdigit() for c in w[0])) and len(w[0]) >= 2]
        print(f"t={t0 + i / 25:.2f}", " ".join(f"{w[0]}@{w[1]},{w[2]},{w[3]}x{w[4]}" for w in ws))
