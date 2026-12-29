"""Stronger classical baselines.

B) peak tracker: anisotropic smoothing of the robust-z foreground, local-maximum detection
   (splits merged fish), anisotropic constant-velocity Hungarian tracking, CFC line rule.
C) virtual gate: y-t slice of the foreground at the counting line; count local maxima
   (one per crossing fish) and assign direction by the time lag between slices taken
   `off` px left and right of the line.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment


class Prep2:
    def __init__(self, stack):
        med = np.median(stack, axis=0)
        self.mask = ndi.binary_erosion(med > 3, iterations=3)
        dev = stack - med[None]
        mad = np.median(np.abs(dev), axis=0) * 1.4826 + 1.0
        self.z = dev / mad[None]
        self.z[:, ~self.mask] = 0
        self.T, self.H, self.W = stack.shape
        self._sm = {}

    def smooth(self, sy, sx):
        key = (sy, sx)
        if key not in self._sm:
            self._sm[key] = ndi.gaussian_filter(self.z, (0, sy, sx))
        return self._sm[key]


def peak_dets(prep, sy, sx, k, py, px):
    sm = prep.smooth(sy, sx)
    noise = np.median(np.abs(sm[:, prep.mask])) * 1.4826 + 1e-6
    mx = ndi.maximum_filter(sm, size=(1, py, px))
    pk = (sm == mx) & (sm > k * noise)
    out = []
    for t in range(prep.T):
        ys, xs = np.nonzero(pk[t])
        out.append(np.stack([xs, ys, sm[t, ys, xs]], 1).astype(float) if len(xs) else np.zeros((0, 3)))
    return out


def track_aniso(dets, dxm, dym, gap, lmin):
    active, done = [], []
    for t, D in enumerate(dets):
        used = set()
        if active and len(D):
            P = np.array([[tr["x"] + tr["vx"] * (t - tr["t"]), tr["y"] + tr["vy"] * (t - tr["t"])] for tr in active])
            dx = np.abs(P[:, None, 0] - D[None, :, 0])
            dy = np.abs(P[:, None, 1] - D[None, :, 1])
            C = (dx / dxm) ** 2 + (dy / dym) ** 2
            C[(dx > dxm) | (dy > dym)] = 1e6
            r, c = linear_sum_assignment(C)
            for i, j in zip(r, c):
                if C[i, j] < 1e6:
                    tr = active[i]
                    dt = t - tr["t"]
                    vx, vy = (D[j, 0] - tr["x"]) / dt, (D[j, 1] - tr["y"]) / dt
                    a = 0.5 if tr["n"] > 1 else 1.0
                    tr["vx"] = (1 - a) * tr["vx"] + a * vx
                    tr["vy"] = (1 - a) * tr["vy"] + a * vy
                    tr["x"], tr["y"], tr["t"] = D[j, 0], D[j, 1], t
                    tr["n"] += 1
                    tr["pts"].append((t, D[j, 0], D[j, 1]))
                    used.add(j)
        nxt = []
        for tr in active:
            (done if t - tr["t"] > gap else nxt).append(tr)
        for j in range(len(D)):
            if j not in used:
                nxt.append(dict(x=D[j, 0], y=D[j, 1], t=t, vx=0.0, vy=0.0, n=1, pts=[(t, D[j, 0], D[j, 1])]))
        active = nxt
    done += active
    return [tr["pts"] for tr in done if len(tr["pts"]) >= lmin]


def gate_count(prep, hw, sy, st, k, pt, py, off):
    """Return (right, left) from local maxima in the gate slice."""
    W = prep.W
    cx = W // 2
    z = prep.z
    g = z[:, :, cx - hw:cx + hw].mean(2)  # (T, H)
    gl = z[:, :, cx - off - hw:cx - off + hw].mean(2)
    gr = z[:, :, cx + off - hw:cx + off + hw].mean(2)
    gs = ndi.gaussian_filter(g, (st, sy))
    gls = ndi.gaussian_filter(gl, (st, sy))
    grs = ndi.gaussian_filter(gr, (st, sy))
    noise = np.median(np.abs(gs)) * 1.4826 + 1e-6
    mx = ndi.maximum_filter(gs, size=(pt, py))
    pk = np.argwhere((gs == mx) & (gs > k * noise))
    r = l = 0
    T = g.shape[0]
    lags = np.arange(-8, 9)
    for t, y in pk:
        t0, t1 = max(0, t - 12), min(T, t + 13)
        y0, y1 = max(0, y - 3), y + 4
        a = gls[t0:t1, y0:y1].mean(1)
        b = grs[t0:t1, y0:y1].mean(1)
        a = a - a.mean()
        b = b - b.mean()
        best, bl = -np.inf, 0
        for L in lags:
            if L >= 0:
                v = np.dot(a[L:], b[:len(b) - L]) if L < len(a) else -np.inf
            else:
                v = np.dot(a[:L], b[-L:])
            if v > best:
                best, bl = v, L
        # bl > 0: left slice lags right slice -> object moved right->left
        if bl > 0:
            l += 1
        elif bl < 0:
            r += 1
    return r, l
