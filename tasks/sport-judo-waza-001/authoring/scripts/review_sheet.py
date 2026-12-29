#!/usr/bin/env python3
"""Review sheet for one planned throw: every `step`-th frame of the live window and the chosen
replay windows, tiled (7 columns). Each tile is labelled with its compilation time; small ticks
and dots mark a 160 px grid in 1280x720 coordinates (for placing mask boxes).

Usage: review_sheet.py <plan.json> <id> <out.jpg> [step=7] [tile_w=274] [cols=7]
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def frames(video, a, b, step, tw, th):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(video),
           "-vf", f"select='not(mod(n\\,{step}))',scale={tw}:{th}", "-vsync", "0",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (tw * th * 3)
    arr = np.frombuffer(raw[: n * tw * th * 3], np.uint8).reshape(n, th, tw, 3)
    return [(a + k * step / 25.0, arr[k].copy()) for k in range(n)]


def main():
    plan = json.loads(Path(sys.argv[1]).read_text())
    tid, out = sys.argv[2], sys.argv[3]
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    tw = int(sys.argv[5]) if len(sys.argv) > 5 else 274
    cols = int(sys.argv[6]) if len(sys.argv) > 6 else 7
    th = int(round(tw * 9 / 16))
    cw = json.loads((ROOT / "work" / "cand_windows.json").read_text())
    vid = cw[tid]["v"]
    video = ROOT / "data_raw" / vid / f"{vid}.mp4"
    label, colour, live, reps = plan[tid]
    rows = []
    for si, (a, b) in enumerate([live] + reps):
        tiles = []
        for t, f in frames(video, a, b, step, tw, th):
            g = tw / 1280.0
            for gx in range(160, 1280, 160):
                for gy in range(160, 720, 160):
                    cv2.circle(f, (int(gx * g), int(gy * g)), 1, (0, 255, 255), -1)
            for gx in range(0, 1280, 160):
                cv2.line(f, (int(gx * g), 0), (int(gx * g), 4), (0, 255, 255), 1)
            for gy in range(0, 720, 160):
                cv2.line(f, (0, int(gy * g)), (4, int(gy * g)), (0, 255, 255), 1)
            cv2.putText(f, f"{'L' if si == 0 else 'R' + str(si)} {t:.2f}", (6, 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3)
            cv2.putText(f, f"{'L' if si == 0 else 'R' + str(si)} {t:.2f}", (6, 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
            tiles.append(f)
        while len(tiles) % cols:
            tiles.append(np.zeros((th, tw, 3), np.uint8))
        for r in range(0, len(tiles), cols):
            rows.append(np.concatenate(tiles[r:r + cols], 1))
        rows.append(np.full((4, tw * cols, 3), 255, np.uint8))
    head = np.zeros((22, tw * cols, 3), np.uint8)
    cv2.putText(head, f"{tid} {vid}  scorer={colour}  official={label}", (6, 16),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.imwrite(out, np.concatenate([head] + rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    main()
