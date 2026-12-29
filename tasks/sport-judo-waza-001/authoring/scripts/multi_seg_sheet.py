#!/usr/bin/env python3
"""Stack tiny-tile strips of several segments into one image.
Usage: python -I multi_seg_sheet.py <out.jpg> <every> <tile_w> <cols> <video>:<t0>:<t1>:<label> ...
"""
import sys

import cv2
import numpy as np


def strip(video, t0, t1, every, tw, cols, label):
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
            cv2.rectangle(t, (0, 0), (len(lab) * 5 + 2, 8), (0, 0, 0), -1)
            cv2.putText(t, lab, (1, 7), cv2.FONT_HERSHEY_PLAIN, 0.55, (0, 255, 255), 1)
            tiles.append(t)
        i += 1
    th = tiles[0].shape[0]
    rows = (len(tiles) + cols - 1) // cols
    s = np.zeros((rows * th + 14, cols * tw, 3), np.uint8)
    cv2.putText(s, label, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
    for k, tl in enumerate(tiles):
        r, c = divmod(k, cols)
        s[14 + r * th:14 + (r + 1) * th, c * tw:(c + 1) * tw] = tl
    return s


def main():
    out, every, tw, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    parts = []
    for spec in sys.argv[5:]:
        video, t0, t1, label = spec.split("|")
        parts.append(strip(video, float(t0), float(t1), every, tw, cols, label))
        parts.append(np.full((4, cols * tw, 3), 128, np.uint8))
    cv2.imwrite(out, np.vstack(parts), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out)


if __name__ == "__main__":
    main()
