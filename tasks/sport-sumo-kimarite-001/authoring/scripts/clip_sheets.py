#!/usr/bin/env python3
"""Evidence contact sheets of the delivered clips: every `step` seconds of every clip, labelled
'<clip> <t>'. Used to verify visually that no caption or overlay survives and that the logo mask
does not hide the wrestlers.

Usage: python -I clip_sheets.py <clips_dir> <out_dir> [step] [tile_width] [cols] [clips_per_sheet]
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
    # flat layout: clips/bNN.mp4, one sheet per group of `per_sheet` clips
    per_sheet = int(sys.argv[6]) if len(sys.argv) > 6 else 10
    allc = sorted(clips.glob("*.mp4"))
    groups = [allc[i:i + per_sheet] for i in range(0, len(allc), per_sheet)]
    for gi, group in enumerate(groups, 1):
        tiles = []
        name = f"{group[0].stem}-{group[-1].stem}"
        for clip in group:
            for t, fr in frames(clip, step):
                th = int(round(fr.shape[0] * tw / fr.shape[1]))
                im = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
                lab = f"{clip.stem} {t:.1f}"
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
        dst = out / f"overlay_check_{name}.jpg"
        cv2.imwrite(str(dst), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(dst, len(tiles), sheet.shape)


if __name__ == "__main__":
    main()
