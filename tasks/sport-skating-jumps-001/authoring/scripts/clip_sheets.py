#!/usr/bin/env python3
"""Evidence contact sheets of the delivered clips: every `step` seconds of every clip of a program,
labelled '<clip> t=<s>'. Used to verify visually that no broadcast text overlay survives and that the
masks do not hide the skater during the jumps.

Usage: python -I clip_sheets.py <clips_dir> <out_dir> [step] [tile_width] [cols]
"""
import sys
from pathlib import Path

import cv2
import numpy as np


def frames(path, step):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    every = max(1, int(round(step * fps)))
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if i % every == 0:
            yield i / fps, fr
        i += 1


def main():
    clips, out = Path(sys.argv[1]), Path(sys.argv[2])
    step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
    tw = int(sys.argv[4]) if len(sys.argv) > 4 else 192
    cols = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    out.mkdir(parents=True, exist_ok=True)
    for pdir in sorted(p for p in clips.iterdir() if p.is_dir()):
        tiles = []
        for clip in sorted(pdir.glob("*.mp4")):
            for t, fr in frames(clip, step):
                th = int(round(fr.shape[0] * tw / fr.shape[1]))
                im = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
                lab = f"{pdir.name}/{clip.stem} {t:.1f}"
                cv2.rectangle(im, (tw - 7 * len(lab) - 4, th - 13), (tw, th), (40, 40, 40), -1)
                cv2.putText(im, lab, (tw - 7 * len(lab) - 2, th - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.33,
                            (0, 255, 255), 1, cv2.LINE_AA)
                tiles.append(im)
        th = tiles[0].shape[0]
        rows = (len(tiles) + cols - 1) // cols
        sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
        for k, im in enumerate(tiles):
            r, c = divmod(k, cols)
            sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = im
        dst = out / f"overlay_check_{pdir.name}.jpg"
        cv2.imwrite(str(dst), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(dst, len(tiles), sheet.shape)


if __name__ == "__main__":
    main()
