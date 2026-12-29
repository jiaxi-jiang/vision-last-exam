"""Build per-clip GT counts from CFC MOT annotations with the CFC line rule.

usage: python -I gt_build.py <annot_dir_loc> <meta_json> <factor> <frames_root> <out_json> <clip> [<clip> ...]
The counting line is the vertical centre line of the *delivered* (downsampled) frame,
mapped back to full-resolution annotation coordinates. Reports per-track details and
endpoint margins to the line.
"""
import json
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from survey_clips import load_gt  # noqa: E402


def main():
    adir, metaj, factor, froot, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
    clips = sys.argv[6:]
    meta = {c["clip_name"]: c for c in json.load(open(metaj))}
    out = {}
    for clip in clips:
        c = meta[clip]
        Wf, Hf = c["width"], c["height"]
        first = sorted(os.listdir(os.path.join(froot, clip)))[0]
        Wd, Hd = Image.open(os.path.join(froot, clip, first)).size
        line_full = (Wd / 2) * factor  # delivered centre line in full-res px (0-indexed)
        tr = load_gt(os.path.join(adir, clip, "gt.txt"))
        r = l = 0
        margin = math.inf
        details = []
        for tid, t in sorted(tr.items()):
            s, e = t[0], t[-1]
            x0 = (s[1] - 1) + s[3] / 2
            x1 = (e[1] - 1) + e[3] / 2
            y0 = (s[2] - 1) + s[4] / 2
            y1 = (e[2] - 1) + e[4] / 2
            margin = min(margin, abs(x0 - line_full), abs(x1 - line_full))
            disp = math.hypot((x1 - x0) / Wf, (y1 - y0) / Hf)
            d = "none"
            if disp >= 0.05:
                if x0 < line_full <= x1:
                    r += 1
                    d = "right"
                elif x0 >= line_full > x1:
                    l += 1
                    d = "left"
            details.append(dict(tid=tid, f0=s[0], f1=e[0], x0=round(x0 / factor, 1), x1=round(x1 / factor, 1),
                                y0=round(y0 / factor, 1), y1=round(y1 / factor, 1), n=len(t), dir=d))
        out[clip] = dict(W=Wd, H=Hd, line_full=line_full, right=r, left=l,
                         margin_full_px=round(margin, 1), fps=c["framerate"], nf=c["num_frames"], tracks=details)
        print(clip[-30:], Wd, Hd, "R", r, "L", l, "margin_full", round(margin, 1), "ntr", len(tr))
    json.dump(out, open(outp, "w"), indent=1)


if __name__ == "__main__":
    main()
