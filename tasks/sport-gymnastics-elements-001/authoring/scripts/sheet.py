#!/usr/bin/env python3
"""Contact sheet by sequential decoding: every `every`-th frame between t0 and t1 (seconds, file time),
labelled with frame index and time.

Usage: python -I sheet.py <video> <out.jpg> <t0> <t1> <every> [cols] [tile_width] [crop x0,y0,x1,y1 fractions]
"""
import sys

import cv2
import numpy as np


def main():
    video, out = sys.argv[1], sys.argv[2]
    t0, t1, every = float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    width = int(sys.argv[7]) if len(sys.argv) > 7 else 240
    crop = [float(v) for v in sys.argv[8].split(",")] if len(sys.argv) > 8 else None
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    i0, i1 = int(round(t0 * fps)), int(round(t1 * fps))
    tiles, i = [], 0
    while i <= i1:
        ok, fr = cap.read()
        if not ok:
            break
        if i >= i0 and (i - i0) % every == 0:
            if crop:
                h, w = fr.shape[:2]
                fr = fr[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
            h, w = fr.shape[:2]
            fr = cv2.resize(fr, (width, int(round(h * width / w))), interpolation=cv2.INTER_AREA)
            lab = f"f{i} {i / fps:.2f}s"
            cv2.rectangle(fr, (0, 0), (len(lab) * 7 + 4, 13), (0, 0, 0), -1)
            cv2.putText(fr, lab, (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1, cv2.LINE_AA)
            tiles.append(fr)
        i += 1
    th, tw = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for k, tl in enumerate(tiles):
        r, c = divmod(k, cols)
        sheet[r * th:r * th + tl.shape[0], c * tw:c * tw + tl.shape[1]] = tl
    cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out, len(tiles), "tiles", sheet.shape, f"fps={fps:.3f}")


if __name__ == "__main__":
    main()
