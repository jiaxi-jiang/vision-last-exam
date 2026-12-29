#!/usr/bin/env python3
"""Carry an in-scene box (e.g. the LED-board scoreboard) through consecutive frames by chaining
frame-to-frame similarity transforms estimated with Shi-Tomasi corners, pyramidal Lucas-Kanade
flow and RANSAC, using features in a margin around the box first and the whole frame as a
fallback (identity if both fail). Adapted from the gymnastics task's track_boxes.py.
All boxes are [x0, y0, x1, y1] in the coordinates of the colour frames (1280x720).
"""
import cv2
import numpy as np

S = 0.5  # flow is computed at 640x360


def small_gray(bgr):
    return cv2.cvtColor(cv2.resize(bgr, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


def _est(a, b, region):
    h, w = a.shape
    mask = None
    if region is not None:
        x0, y0, x1, y1 = [int(v * S) for v in region]
        mask = np.zeros_like(a)
        mask[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = 255
        if mask.sum() == 0:
            return None
    p0 = cv2.goodFeaturesToTrack(a, 300, 0.01, 6, mask=mask)
    if p0 is None or len(p0) < 8:
        return None
    p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, winSize=(31, 31), maxLevel=4)
    ok = st.ravel() == 1
    if ok.sum() < 8:
        return None
    M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None or inl.sum() < 8:
        return None
    M = M.copy()
    M[:, 2] /= S
    return M


def _apply(M, box):
    x0, y0, x1, y1 = box
    pts = np.array([[x0, y0], [x1, y0], [x0, y1], [x1, y1]], np.float64)
    q = pts @ M[:, :2].T + M[:, 2]
    return [float(q[:, 0].min()), float(q[:, 1].min()), float(q[:, 0].max()), float(q[:, 1].max())]


def step(gray, i, j, box, margin=160):
    reg = [box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin]
    M = _est(gray[i], gray[j], reg)
    if M is None:
        M = _est(gray[i], gray[j], None)
    if M is None:
        return list(box)
    return _apply(M, box)


def propagate(gray, ref, box, lo, hi):
    """Boxes for frames lo..hi (inclusive) starting from `box` at frame ref. Returns dict."""
    out = {ref: list(box)}
    b = list(box)
    for i in range(ref, hi):
        b = step(gray, i, i + 1, b)
        out[i + 1] = b
    b = list(box)
    for i in range(ref, lo, -1):
        b = step(gray, i, i - 1, b)
        out[i - 1] = b
    return out
