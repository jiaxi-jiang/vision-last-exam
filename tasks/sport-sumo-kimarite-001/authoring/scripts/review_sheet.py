#!/usr/bin/env python3
"""Bout review sheet: (A) the whole bout at a coarse step, (B) the decisive window frame by frame,
both cropped to the action. Used to check each official kimarite call against the footage.

Usage: python -I review_sheet.py <video> <out.jpg> <t0> <t1> <td0> <td1>
         [stepA=0.4] [frame_stepB=2] [crop x0,y0,x1,y1 fractions] [tileA=200] [tileB=320] [colsB=8]
"""
import sys

import cv2
import numpy as np


def grab(cap, fps, frames, crop, width, label_fmt):
    out = []
    for fi in frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, fr = cap.read()
        if not ok:
            break
        h, w = fr.shape[:2]
        if crop:
            fr = fr[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
        h, w = fr.shape[:2]
        fr = cv2.resize(fr, (width, int(round(h * width / w))), interpolation=cv2.INTER_AREA)
        lab = label_fmt(fi / fps)
        cv2.rectangle(fr, (0, 0), (len(lab) * 7 + 4, 13), (0, 0, 0), -1)
        cv2.putText(fr, lab, (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 255, 255), 1, cv2.LINE_AA)
        out.append(fr)
    return out


def grid(tiles, cols):
    th, tw = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    g = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        g[r * th:r * th + t.shape[0], c * tw:c * tw + t.shape[1]] = t
    return g


def main():
    a = sys.argv
    video, out = a[1], a[2]
    t0, t1, d0, d1 = map(float, a[3:7])
    stepA = float(a[7]) if len(a) > 7 else 0.4
    fstepB = int(a[8]) if len(a) > 8 else 2
    crop = [float(v) for v in a[9].split(",")] if len(a) > 9 and a[9] != "-" else None
    tileA = int(a[10]) if len(a) > 10 else 200
    tileB = int(a[11]) if len(a) > 11 else 320
    colsB = int(a[12]) if len(a) > 12 else 8
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    fa = [int(round((t0 + k * stepA) * fps)) for k in range(int((t1 - t0) / stepA) + 1)]
    fb = list(range(int(round(d0 * fps)), int(round(d1 * fps)) + 1, fstepB))
    A = grab(cap, fps, fa, crop, tileA, lambda t: f"{t:.1f}")
    B = grab(cap, fps, fb, crop, tileB, lambda t: f"{t:.2f}")
    gA = grid(A, max(1, (colsB * tileB) // tileA))
    gB = grid(B, colsB)
    W = max(gA.shape[1], gB.shape[1])
    pad = lambda g: np.pad(g, ((0, 0), (0, W - g.shape[1]), (0, 0)))
    sheet = np.vstack([pad(gA), np.full((6, W, 3), 255, np.uint8), pad(gB)])
    cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out, len(A), len(B), sheet.shape)


if __name__ == "__main__":
    main()
