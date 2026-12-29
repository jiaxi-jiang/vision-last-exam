"""Classical CV baseline for directional fish counting in sonar clips.

Pipeline: temporal-median background -> robust z-score foreground -> Gaussian
smoothing -> threshold -> connected components -> constant-velocity Hungarian
tracking with gating and gap bridging -> CFC line rule (first/last centroid on
opposite sides of x = W/2, displacement >= 0.05 of the normalised frame).

Library usage: detections(frames, k, sigma, amin) and track_count(dets, W, H, ...).
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment


def load_stack(fdir, n=None):
    import glob
    from PIL import Image
    files = sorted(glob.glob(f"{fdir}/*.jpg"))
    if n:
        files = files[:n]
    return np.stack([np.asarray(Image.open(f).convert("L"), dtype=np.float32) for f in files])


class Prep:
    def __init__(self, stack, bg_mode="median"):
        self.stack = stack
        med = np.median(stack, axis=0)
        self.mask = ndi.binary_erosion(med > 3, iterations=3)
        dev = stack - med[None]
        mad = np.median(np.abs(dev), axis=0) * 1.4826 + 1.0
        self.z = dev / mad[None]
        self.z[:, ~self.mask] = 0
        self._sm = {}

    def smoothed(self, sigma):
        if sigma not in self._sm:
            self._sm[sigma] = np.stack([ndi.gaussian_filter(f, sigma) for f in self.z])
        return self._sm[sigma]


def detections(prep, k, sigma, amin, open_it=0):
    sm = prep.smoothed(sigma)
    # threshold relative to noise of the smoothed z map
    noise = np.median(np.abs(sm[:, prep.mask])) * 1.4826 + 1e-6
    out = []
    for f in sm:
        b = f > k * noise
        if open_it:
            b = ndi.binary_opening(b, iterations=open_it)
        lab, n = ndi.label(b)
        if n == 0:
            out.append(np.zeros((0, 3)))
            continue
        idx = np.arange(1, n + 1)
        areas = ndi.sum(b, lab, idx)
        keep = idx[areas >= amin]
        if len(keep) == 0:
            out.append(np.zeros((0, 3)))
            continue
        w = np.clip(f, 0, None)
        cy = ndi.sum(w * np.arange(f.shape[0])[:, None], lab, keep) / ndi.sum(w, lab, keep)
        cx = ndi.sum(w * np.arange(f.shape[1])[None, :], lab, keep) / ndi.sum(w, lab, keep)
        out.append(np.stack([cx, cy, areas[keep - 1]], 1))
    return out


def track(dets, dmax, gap, lmin):
    active = []  # dict: pts list[(t,x,y)], vx, vy, miss
    done = []
    for t, D in enumerate(dets):
        P = np.array([[tr["pts"][-1][1] + tr["vx"] * (tr["miss"] + 1),
                       tr["pts"][-1][2] + tr["vy"] * (tr["miss"] + 1)] for tr in active]).reshape(-1, 2)
        used = set()
        if len(active) and len(D):
            C = np.linalg.norm(P[:, None, :] - D[None, :, :2], axis=2)
            r, c = linear_sum_assignment(C)
            for i, j in zip(r, c):
                if C[i, j] <= dmax:
                    tr = active[i]
                    lt, lx, ly = tr["pts"][-1]
                    dt = t - lt
                    nvx, nvy = (D[j, 0] - lx) / dt, (D[j, 1] - ly) / dt
                    tr["vx"] = 0.5 * tr["vx"] + 0.5 * nvx if len(tr["pts"]) > 1 else nvx
                    tr["vy"] = 0.5 * tr["vy"] + 0.5 * nvy if len(tr["pts"]) > 1 else nvy
                    tr["pts"].append((t, D[j, 0], D[j, 1]))
                    tr["miss"] = -1
                    used.add(j)
        nxt = []
        for tr in active:
            tr["miss"] += 1
            if tr["miss"] > gap:
                done.append(tr)
            else:
                nxt.append(tr)
        for j in range(len(D)):
            if j not in used:
                nxt.append({"pts": [(t, D[j, 0], D[j, 1])], "vx": 0.0, "vy": 0.0, "miss": 0})
        active = nxt
    done += active
    return [tr["pts"] for tr in done if len(tr["pts"]) >= lmin]


def count(tracks, W, H, line=None, filt=0.05):
    X = W / 2 if line is None else line
    r = l = 0
    for pts in tracks:
        (_, x0, y0), (_, x1, y1) = pts[0], pts[-1]
        if np.hypot((x1 - x0) / W, (y1 - y0) / H) < filt:
            continue
        if x0 < X <= x1:
            r += 1
        elif x0 >= X > x1:
            l += 1
    return r, l


def load_mp4(path):
    """Decode a gray mp4 (yuv420p) to float32 stack (T,H,W) via ffmpeg (luma only)."""
    import json as _j
    import subprocess
    info = _j.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "json", path],
                                   capture_output=True, text=True).stdout)["streams"][0]
    w, h = info["width"], info["height"]
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
