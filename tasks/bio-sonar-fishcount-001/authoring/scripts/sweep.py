"""Parameter sweep of the classical baseline over delivered mp4 clips (parallel over clips).

usage: python -I sweep.py <mp4_dir> <gt_json> <out_csv> <nproc> [clip ...]
gt_json: work/gt_nushagak.json (uses right/left per clip).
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

KS = [2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0]
SIGMAS = [1.0, 2.0, 3.0]
AMINS = [10, 25, 50, 100, 200]
DMAX = [8, 12, 18, 25, 35]
GAPS = [0, 1, 2, 4, 6]
LMINS = [3, 5, 8, 12, 16]


def run_clip(args):
    mp4dir, clip, gr, gl = args
    t0 = time.time()
    st = B.load_mp4(os.path.join(mp4dir, clip + ".mp4"))
    H, W = st.shape[1:]
    prep = B.Prep(st)
    rows = []
    for k, s, a in itertools.product(KS, SIGMAS, AMINS):
        dets = B.detections(prep, k, s, a)
        for dm, gp, lm in itertools.product(DMAX, GAPS, LMINS):
            tr = B.track(dets, dm, gp, lm)
            r, l = B.count(tr, W, H)
            rows.append((clip, k, s, a, dm, gp, lm, r, l, gr, gl, int(r == gr and l == gl)))
    print(clip[-30:], f"{time.time() - t0:.0f}s", flush=True)
    return rows


def main():
    mp4dir, gtj, outp, nproc = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    gt = json.load(open(gtj))
    clips = sys.argv[5:] or sorted(gt)
    jobs = [(mp4dir, c, gt[c]["right"], gt[c]["left"]) for c in clips]
    with Pool(nproc) as pool:
        res = pool.map(run_clip, jobs)
    with open(outp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clip", "k", "sigma", "amin", "dmax", "gap", "lmin", "r", "l", "gt_r", "gt_l", "exact"])
        for rows in res:
            w.writerows(rows)


if __name__ == "__main__":
    main()
