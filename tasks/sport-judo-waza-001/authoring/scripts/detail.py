#!/usr/bin/env python3
"""Stack several labelled frame strips (each: window, step, optional crop) from one video into one sheet.
Usage: python -I detail.py <video> <out.jpg> <tile_w> <cols> "<t0>,<t1>,<every>[,x0,y0,x1,y1]" ...
Crop values are fractions of the frame.
"""
import sys

import cv2
import numpy as np


def strip(cap, fps, t0, t1, every, crop, tw, cols):
    i0, i1 = int(round(t0 * fps)), int(round(t1 * fps))
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, i0))
    i = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
    tiles = []
    while i <= i1:
        ok, fr = cap.read()
        if not ok:
            break
        if (i - i0) % every == 0:
            if crop:
                h, w = fr.shape[:2]
                fr = fr[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
            h, w = fr.shape[:2]
            t = cv2.resize(fr, (tw, int(round(h * tw / w))), interpolation=cv2.INTER_AREA)
            lab = f"{i / fps:.2f}"
            cv2.rectangle(t, (0, 0), (len(lab) * 6 + 3, 10), (0, 0, 0), -1)
            cv2.putText(t, lab, (1, 8), cv2.FONT_HERSHEY_PLAIN, 0.65, (0, 255, 255), 1)
            tiles.append(t)
        i += 1
    th = max(t.shape[0] for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    s = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for k, tl in enumerate(tiles):
        r, c = divmod(k, cols)
        s[r * th:r * th + tl.shape[0], c * tw:(c + 1) * tw] = tl
    return s


def main():
    video, out, tw, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    parts = []
    for spec in sys.argv[5:]:
        v = [float(x) for x in spec.split(",")]
        crop = v[3:7] if len(v) >= 7 else None
        parts.append(strip(cap, fps, v[0], v[1], int(v[2]), crop, tw, cols))
        parts.append(np.full((3, cols * tw, 3), 200, np.uint8))
    cv2.imwrite(out, np.vstack(parts), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out)


if __name__ == "__main__":
    main()
