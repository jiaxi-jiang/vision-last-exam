#!/usr/bin/env python3
"""Propagate in-scene boxes (e.g. arena name displays) through a clip by chaining frame-to-frame
similarity transforms estimated from LK optical flow on corner features near the box (RANSAC);
falls back to global features, then to identity. Used to black out in-scene text that moves with
the camera.

track(frames_gray, ref_idx, box) -> list of [x0, y0, x1, y1] per frame (1280x720 coords)
CLI (review): track_boxes.py <video> <ref> <x,y,w,h> <out.jpg> [every]
"""
import sys
import cv2
import numpy as np

S = 0.5  # work at 640x360


def _est(a, b, region):
    """similarity transform mapping points in frame a to frame b (full-res coords)."""
    h, w = a.shape
    mask = None
    if region is not None:
        x0, y0, x1, y1 = [int(v * S) for v in region]
        mask = np.zeros_like(a)
        mask[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = 255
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


def track(gray_small, ref, box_xywh, margin=160):
    n = len(gray_small)
    x, y, w, h = box_xywh
    boxes = [None] * n
    boxes[ref] = [x, y, x + w, y + h]
    for rng in (range(ref, n - 1), range(ref, 0, -1)):
        for i in rng:
            j = i + 1 if rng.step == 1 else i - 1
            b = boxes[i]
            reg = [b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin]
            M = _est(gray_small[i], gray_small[j], reg)
            if M is None:
                M = _est(gray_small[i], gray_small[j], None)
            if M is None:
                M = np.array([[1, 0, 0], [0, 1, 0]], np.float64)
            boxes[j] = _apply(M, b)
    return boxes


def load_small(path):
    cap = cv2.VideoCapture(str(path))
    out, col = [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        col.append(f)
        out.append(cv2.cvtColor(cv2.resize(f, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY))
    return out, col


if __name__ == "__main__":
    v, ref, box, out = sys.argv[1], int(sys.argv[2]), [int(t) for t in sys.argv[3].split(',')], sys.argv[4]
    every = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    g, col = load_small(v)
    bx = track(g, ref, box)
    tiles = []
    for i in range(0, len(col), every):
        f = col[i].copy()
        b = [int(round(t)) for t in bx[i]]
        cv2.rectangle(f, (b[0], b[1]), (b[2], b[3]), (0, 0, 255), 3)
        f = cv2.resize(f, (480, 270))
        cv2.putText(f, f"f{i}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(f)
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(out, np.concatenate([np.concatenate(tiles[r:r + 4], 1) for r in range(0, len(tiles), 4)], 0))
