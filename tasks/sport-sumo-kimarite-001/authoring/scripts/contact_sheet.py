#!/usr/bin/env python3
"""Contact sheet of a video: frames every `step` seconds between t0 and t1, labelled with timestamps.

Usage: python -I contact_sheet.py <video> <out.jpg> <t0> <t1> <step> [cols] [width] [crop x0,y0,x1,y1 as fractions]
"""
import sys

import cv2
import numpy as np


def main():
    video, out = sys.argv[1], sys.argv[2]
    t0, t1, step = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    width = int(sys.argv[7]) if len(sys.argv) > 7 else 256
    crop = [float(v) for v in sys.argv[8].split(",")] if len(sys.argv) > 8 else None
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    tiles = []
    t = t0
    while t <= t1 + 1e-9:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
        ok, fr = cap.read()
        if not ok:
            break
        if crop:
            h, w = fr.shape[:2]
            fr = fr[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
        h, w = fr.shape[:2]
        fr = cv2.resize(fr, (width, int(round(h * width / w))), interpolation=cv2.INTER_AREA)
        lab = f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
        cv2.rectangle(fr, (0, 0), (len(lab) * 7 + 4, 13), (0, 0, 0), -1)
        cv2.putText(fr, lab, (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 255, 255), 1, cv2.LINE_AA)
        tiles.append(fr)
        t += step
    if not tiles:
        sys.exit("no frames")
    th, tw = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, tl in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * th:r * th + tl.shape[0], c * tw:c * tw + tl.shape[1]] = tl
    cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out, len(tiles), "tiles", sheet.shape)


if __name__ == "__main__":
    main()
