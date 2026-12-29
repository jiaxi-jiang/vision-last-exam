#!/usr/bin/env python3
"""Automated per-frame check for surviving broadcast graphics in the delivered clips.

A broadcast graphic is fixed to the frame while the camera pans. For every clip, every frame is
decoded and downscaled to 480x270 grayscale. Over sliding 1 s windows (25 frames, stride 5), the
script marks pixels that are temporally static (std < STD_T), sharply textured (gradient magnitude >
GRAD_T) and outside the two black masks (dilated by 6 px). It reports, per clip, the largest
connected static-textured blob of any window, and saves a crop strip of the worst window when the
blob is larger than REPORT_AREA px (at 480x270), for visual review.

A window in which the camera itself is still (median temporal std over the frame < 1.0) is skipped
for blob scoring but counted, since then everything is "static".

Usage: python -I static_overlay_check.py <clips_dir> <out_json> <strip_dir> [masks_720_json]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

W, H = 480, 270
STD_T, GRAD_T, REPORT_AREA = 2.0, 40.0, 60
# masks in 1280x720 output coordinates (= 1080p boxes * 2/3)
MASKS_720 = []  # filled from argv[4] (JSON list of [x, y, w, h] in 1280x720), default none


def mask_img():
    m = np.zeros((H, W), bool)
    s = W / 1280
    for x, y, w, h in MASKS_720:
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
        g = cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        out.append(g.astype(np.float32))
    cap.release()
    return np.stack(out)


def main():
    clips = Path(sys.argv[1])
    out_json = Path(sys.argv[2])
    strips = Path(sys.argv[3])
    strips.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 4:
        MASKS_720.extend(tuple(m) for m in json.loads(sys.argv[4]))
    excl = mask_img()
    res = {}
    for p in sorted(clips.glob("*.mp4")):
        cid = p.stem
        fr = read_all(p)
        n = len(fr)
        best = (0, None, None)
        still = 0
        for s in range(0, max(1, n - 25 + 1), 5):
            win = fr[s:s + 25]
            sd = win.std(0)
            if np.median(sd) < 1.0:
                still += 1
                continue
            mean = win.mean(0)
            gx = cv2.Sobel(mean, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(mean, cv2.CV_32F, 0, 1, ksize=3)
            grad = np.hypot(gx, gy)
            cand = (sd < STD_T) & (grad > GRAD_T) & ~excl
            cand = ndimage.binary_closing(cand, np.ones((3, 3)))
            lab, k = ndimage.label(cand)
            if k == 0:
                continue
            areas = ndimage.sum(cand, lab, range(1, k + 1))
            i = int(np.argmax(areas))
            if areas[i] > best[0]:
                sl = ndimage.find_objects(lab)[i]
                best = (float(areas[i]), s, [int(sl[1].start), int(sl[0].start), int(sl[1].stop), int(sl[0].stop)])
        res[cid] = dict(frames=n, max_static_textured_blob_px=best[0], window_start_frame=best[1],
                        bbox_480x270=best[2], still_camera_windows=still)
        if best[0] > REPORT_AREA:
            s = best[1]
            x0, y0, x1, y1 = best[2]
            pad = 20
            tiles = []
            for j in range(s, min(n, s + 25), 6):
                t = fr[j][max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
                tiles.append(cv2.resize(t, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
            hmax = max(t.shape[0] for t in tiles)
            tiles = [np.pad(t, ((0, hmax - t.shape[0]), (0, 4))) for t in tiles]
            cv2.imwrite(str(strips / f"{cid}_f{s}.png"), np.concatenate(tiles, 1).astype(np.uint8))
        print(cid, res[cid])
    out_json.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
