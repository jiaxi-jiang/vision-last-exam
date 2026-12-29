"""Sweep the stronger baselines (peak tracker 'B', virtual gate 'C') over delivered mp4 clips.

usage: python -I sweep2.py <mp4_dir> <gt_json> <out_prefix> <nproc> [clip ...]
writes <out_prefix>_B.csv and <out_prefix>_C.csv (same columns as sweep.py; params packed).
"""
import csv
import itertools
import json
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_cv as B  # noqa: E402
import baseline_cv2 as B2  # noqa: E402

B_SM = [(1.0, 2.0), (1.5, 4.0), (2.0, 6.0)]
B_K = [3.0, 4.0, 5.0, 6.0, 8.0]
B_PK = [(7, 15), (11, 25), (15, 41)]
B_DX = [8, 12, 18]
B_DY = [3, 5, 8]
B_GAP = [1, 3, 6]
B_LMIN = [5, 10, 15]

C_HW = [1, 3, 5]
C_SY = [1.0, 2.0]
C_ST = [1.0, 2.0]
C_K = [3.0, 4.0, 5.0, 6.0, 8.0, 10.0]
C_PT = [5, 9, 13]
C_PY = [5, 9, 15]
C_OFF = [6, 12]


def run_clip(args):
    mp4dir, clip, gr, gl = args
    t0 = time.time()
    st = B.load_mp4(os.path.join(mp4dir, clip + ".mp4"))
    p = B2.Prep2(st)
    rows_b, rows_c = [], []
    for (sy, sx), k, (py, px) in itertools.product(B_SM, B_K, B_PK):
        dets = B2.peak_dets(p, sy, sx, k, py, px)
        for dxm, dym, gp, lm in itertools.product(B_DX, B_DY, B_GAP, B_LMIN):
            r, l = B.count(B2.track_aniso(dets, dxm, dym, gp, lm), p.W, p.H)
            rows_b.append((clip, f"{sy}/{sx}/{k}/{py}/{px}/{dxm}/{dym}/{gp}/{lm}", r, l, gr, gl, int(r == gr and l == gl)))
    for hw, sy, stt, k, pt, py, off in itertools.product(C_HW, C_SY, C_ST, C_K, C_PT, C_PY, C_OFF):
        r, l = B2.gate_count(p, hw, sy, stt, k, pt, py, off)
        rows_c.append((clip, f"{hw}/{sy}/{stt}/{k}/{pt}/{py}/{off}", r, l, gr, gl, int(r == gr and l == gl)))
    print(clip[-30:], f"{time.time() - t0:.0f}s", flush=True)
    return rows_b, rows_c


def main():
    mp4dir, gtj, pref, nproc = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    gt = json.load(open(gtj))
    clips = sys.argv[5:] or sorted(gt)
    jobs = [(mp4dir, c, gt[c]["right"], gt[c]["left"]) for c in clips]
    with Pool(nproc) as pool:
        res = pool.map(run_clip, jobs)
    for i, tag in enumerate("BC"):
        with open(f"{pref}_{tag}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["clip", "cfg", "r", "l", "gt_r", "gt_l", "exact"])
            for rr in res:
                w.writerows(rr[i])


if __name__ == "__main__":
    main()
