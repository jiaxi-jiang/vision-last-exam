#!/usr/bin/env python3
"""OCR every broadcast frame sample of a compilation with the tesseract CLI (sparse text mode).

Usage: python -I ocr_scan.py <video> <out.json> [fps=2] [workers=12]
Frames are dumped with ffmpeg to a temporary directory, OCR'd in parallel, then deleted.
Output: {"fps": fps, "frames": [[t_sec, text], ...]}
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def ocr(p):
    r = subprocess.run(["tesseract", str(p), "-", "--psm", "11"], capture_output=True, text=True)
    return " ".join(r.stdout.split())


def main():
    video, out = sys.argv[1], Path(sys.argv[2])
    fps = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps}", "-q:v", "2",
                        f"{td}/f%05d.jpg"], check=True)
        files = sorted(Path(td).glob("f*.jpg"))
        with ThreadPoolExecutor(workers) as ex:
            texts = list(ex.map(ocr, files))
    # ffmpeg fps filter: output frame k (1-based) is centred at (k-1)/fps (+ half-frame rounding)
    frames = [[round((k) / fps, 2), t] for k, t in enumerate(texts)]
    out.write_text(json.dumps(dict(fps=fps, video=video, frames=frames)))
    print(out, len(frames))


if __name__ == "__main__":
    main()
