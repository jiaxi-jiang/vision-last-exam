#!/usr/bin/env python3
"""Small-tile overview sheet of one compilation segment (every `every`-th frame), labelled with compilation time.
Usage: python -I seg_sheet.py <video> <out.jpg> <t0> <t1> [every=10] [cols=15] [tile_w=128]
"""
import sys

import cv2
import numpy as np


def main():
    video, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    every = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    cols = int(sys.argv[6]) if len(sys.argv) > 6 else 15
    tw = int(sys.argv[7]) if len(sys.argv) > 7 else 128
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    i0, i1 = int(t0 * fps), int(t1 * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, i0 - 1))
    i = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
    tiles = []
    while i <= i1:
        ok, fr = cap.read()
        if not ok:
            break
        if i >= i0 and (i - i0) % every == 0:
            h, w = fr.shape[:2]
            t = cv2.resize(fr, (tw, int(round(h * tw / w))), interpolation=cv2.INTER_AREA)
            lab = f"{i / fps:.1f}"
            cv2.rectangle(t, (0, 0), (len(lab) * 6 + 3, 10), (0, 0, 0), -1)
            cv2.putText(t, lab, (1, 8), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        i += 1
    th, tw_ = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * th, cols * tw_, 3), np.uint8)
    for k, tl in enumerate(tiles):
        r, c = divmod(k, cols)
        sheet[r * th:(r + 1) * th, c * tw_:(c + 1) * tw_] = tl
    cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out, len(tiles))


if __name__ == "__main__":
    main()
