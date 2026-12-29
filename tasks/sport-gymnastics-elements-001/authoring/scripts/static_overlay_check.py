#!/usr/bin/env python3
"""Automated per-frame check for surviving broadcast graphics in the delivered clips.

A broadcast graphic is fixed to the frame while the camera moves. For every clip, every frame is
decoded and downscaled to 480x270 grayscale. Over sliding 1 s windows (fps frames, stride 5), the
script marks pixels that are temporally static (std < STD_T), sharply textured (gradient magnitude >
GRAD_T) and outside the clip's static black masks (dilated by 6 px). It reports, per clip, the largest
connected static-textured blob of any window, and saves a crop strip of the worst window when the
blob is larger than REPORT_AREA px (at 480x270), for visual review.
Windows in which the camera itself is still (median temporal std < 1.0) are skipped (counted).

Usage: python -I static_overlay_check.py <clip_spec.json> <clips_dir> <out_json> <strip_dir>
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

W, H = 480, 270
STD_T, GRAD_T, REPORT_AREA = 2.0, 40.0, 60


def mask_img(masks):
    m = np.zeros((H, W), bool)
    s = W / 1280
    for x, y, w, h in masks:
        x0, y0 = int(x * s) - 6, int(y * s) - 6
        x1, y1 = int((x + w) * s + 0.999) + 6, int((y + h) * s + 0.999) + 6
        m[max(0, y0):y1, max(0, x0):x1] = True
    return m


def read_all(path):
    cap = cv2.VideoCapture(str(path))
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32))
    cap.release()
    return np.stack(out)


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    clips, out_json, strips = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    strips.mkdir(parents=True, exist_ok=True)
    res = {}
    for c in spec:
        excl = mask_img(c["static_masks"])
        fr = read_all(clips / f"{c['clip']}.mp4")
        n, win_len = len(fr), int(round(c["fps"]))
        best, still, nwin = (0, None, None), 0, 0
        for s in range(0, max(1, n - win_len + 1), 5):
            win = fr[s:s + win_len]
            sd = win.std(0)
            nwin += 1
            if np.median(sd) < 1.0:
                still += 1
                continue
            mean = win.mean(0)
            grad = np.hypot(cv2.Sobel(mean, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(mean, cv2.CV_32F, 0, 1, ksize=3))
            cand = ndimage.binary_closing((sd < STD_T) & (grad > GRAD_T) & ~excl, np.ones((3, 3)))
            lab, k = ndimage.label(cand)
            if k == 0:
                continue
            areas = ndimage.sum(cand, lab, range(1, k + 1))
            i = int(np.argmax(areas))
            if areas[i] > best[0]:
                sl = ndimage.find_objects(lab)[i]
                best = (float(areas[i]), s, [int(sl[1].start), int(sl[0].start), int(sl[1].stop), int(sl[0].stop)])
        res[c["clip"]] = dict(frames=n, windows=nwin, still_camera_windows=still, max_static_textured_blob_px=best[0],
                              window_start_frame=best[1], bbox_480x270=best[2])
        if best[0] > REPORT_AREA:
            s = best[1]
            x0, y0, x1, y1 = best[2]
            pad = 20
            tiles = []
            for j in range(s, min(n, s + win_len), 6):
                t = fr[j][max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
                tiles.append(cv2.resize(t, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
            hmax = max(t.shape[0] for t in tiles)
            tiles = [np.pad(t, ((0, hmax - t.shape[0]), (0, 4))) for t in tiles]
            cv2.imwrite(str(strips / f"{c['clip']}_f{s}.png"), np.concatenate(tiles, 1).astype(np.uint8))
        print(c["clip"], res[c["clip"]], flush=True)
    out_json.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
