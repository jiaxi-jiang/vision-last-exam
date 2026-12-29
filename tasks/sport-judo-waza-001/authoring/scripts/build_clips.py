#!/usr/bin/env python3
"""Cut, mask and encode the judo throw clips.

Usage: python -I build_clips.py <clip_spec.json> <clips_out_dir> <log_dir> [crf] [only_ids,comma]

Each clip = its segments (live shot, then one or two broadcast replays) from the 1080p25 IJF
compilation, decoded and scaled to 1280x720, joined with 4 black frames between segments.
Opaque black masks:
  * auto: the IJF scoreboard on the LED boards, found per frame by colour (sb_detect.detect);
    detections narrower than 7% of the frame or in tracks shorter than 4 frames are dropped
    (blue judogi); the largest detection of each board is carried through the whole segment by
    LK tracking (track_boxes), and each run of detections is also carried 12 frames past both
    ends, to cover blur, occlusion and partly visible boards. A second detector OCRs every 3rd
    frame (tesseract) for the white athlete's country code or family name on the board's top
    row; a hit implies a board block if the board's saturated blue row lies just below it; these
    blocks are carried through the segment the same way;
  * tracked: a box given at time t, carried through the whole segment by LK tracking;
  * keyed: boxes [t, x0, y0, x1, y1] linearly interpolated between keys (only inside the key range);
  * static: [t0, t1, x0, y0, x1, y1] fixed boxes for a time range.
All boxes are in 1280x720 coordinates and padded by PAD px. Output is H.264 yuv420p at 25 fps,
no audio, no container metadata, SEI NAL units removed. <log_dir>/<clip>_boxes.json logs boxes.
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_detect  # noqa: E402
import track_boxes  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS, PAD, GAP, MIN_TRACK, OCR_EVERY = 1280, 720, 25, 12, 4, 4, 3


def decode(video, a, b):
    n = int(round((b - a) * FPS))
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", str(video), "-frames:v", str(n),
           "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    k = len(raw) // (W * H * 3)
    return [np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3], np.uint8).reshape(H, W, 3).copy() for i in range(k)]


def ocr_words(f, tmpdir):
    fp = Path(tmpdir) / "o.png"
    cv2.imwrite(str(fp), f)
    out = subprocess.run(["tesseract", str(fp), "-", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    words = []
    for line in out.splitlines()[1:]:
        w = line.split("\t")
        if len(w) > 11 and w[11].strip() and float(w[10]) > 40:
            words.append((w[11].strip(), int(w[6]), int(w[7]), int(w[8]), int(w[9])))
    return words


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[-1]


def blue_below(hsv, x0, y0, x1, y1):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 - x0 < 10 or y1 - y0 < 4:
        return 0.0
    r = hsv[y0:y1, x0:x1]
    return float(((r[..., 0] >= 100) & (r[..., 0] <= 128) & (r[..., 1] > 170) & (r[..., 2] > 120)).mean())


def ocr_anchors(f, words, code_w, names_w):
    """Scoreboard blocks implied by the white athlete's country code or family name on the board's
    top row, accepted only if the board's saturated blue row is found below the word."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    out = []
    for t, x, y, w, h in words:
        letters = "".join(ch for ch in t if ch.isalpha())
        if code_w and len(letters) <= 5 and code_w in letters.upper() and letters.isupper() and h >= 8:
            if blue_below(hsv, x - 3 * h, y + 1.1 * h, x + 9 * h, y + 2.6 * h) >= 0.3:
                out.append([x - 3.6 * h, y - 1.4 * h, x + 11 * h, y + 6.5 * h])
        elif len(letters) >= 4 and letters.isupper() and any(lev(letters, nm) <= (1 if len(nm) >= 6 else 0) for nm in names_w) and h >= 6:
            if blue_below(hsv, x - h, y + 4.2 * h, x + 20 * h, y + 6.5 * h) >= 0.3:
                out.append([x - 3 * h, y - 1 * h, x + 27 * h, y + 13 * h])
    return out


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


def seg_boxes(frames, seg, anchors=None):
    n = len(frames)
    boxes = [[] for _ in range(n)]
    gray = None
    t0 = seg["a"]
    if seg.get("auto", True) or seg.get("tracked"):
        gray = [track_boxes.small_gray(f) for f in frames]
    if seg.get("auto", True):
        det = []
        for f in frames:
            d = [b for b in sb_detect.detect(f) if (b[2] - b[0]) >= 0.07 * W and (b[3] - b[1]) >= 25]
            det.append(d)
        # link detections into tracks (IoU > 0.2 with a detection 1-2 frames earlier); a blue
        # judogi can pass the colour test for a frame or two, the board persists: keep tracks
        # with detections on >= MIN_TRACK frames
        tid = [[-1] * len(det[i]) for i in range(n)]
        parent = []
        for i in range(n):
            for k, b in enumerate(det[i]):
                best = -1
                for j in (i - 1, i - 2):
                    if j < 0:
                        continue
                    for kk, c in enumerate(det[j]):
                        if iou(b, c) > 0.2:
                            best = tid[j][kk]
                            break
                    if best >= 0:
                        break
                if best < 0:
                    parent.append(0)
                    best = len(parent) - 1
                tid[i][k] = best
                parent[best] += 1
        keep = [[b for k, b in enumerate(det[i]) if parent[tid[i][k]] >= MIN_TRACK] for i in range(n)]
        if seg.get("ocr", True) and (anchors or {}).get("code_w"):
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                for i in range(0, n, OCR_EVERY):
                    keep[i] += ocr_anchors(frames[i], ocr_words(frames[i], td), anchors["code_w"], anchors["names_w"])
        for i in range(n):
            boxes[i] += keep[i]
        # anchors: the largest detection of each scoreboard instance is carried through the
        # whole segment (the board is fixed in the scene), covering occluded/edge fragments
        covered = [[] for _ in range(n)]
        cand = sorted(((b[2] - b[0]) * (b[3] - b[1]), i, b) for i in range(n) for b in keep[i])
        for _, i, b in reversed(cand):
            if any(iou(b, c) > 0.1 for c in covered[i]):
                continue
            for j, bb in track_boxes.propagate(gray, i, b, 0, n - 1).items():
                covered[j].append(bb)
                boxes[j].append(bb)
        # bridge: carry every detection at a run boundary 12 frames outward
        for i in range(n):
            for b in keep[i]:
                prev_has = i > 0 and any(iou(b, c) > 0.2 for c in keep[i - 1])
                next_has = i < n - 1 and any(iou(b, c) > 0.2 for c in keep[i + 1])
                if not prev_has:
                    pr = track_boxes.propagate(gray, i, b, max(0, i - 12), i)
                    for j, bb in pr.items():
                        if j != i:
                            boxes[j].append(bb)
                if not next_has:
                    pr = track_boxes.propagate(gray, i, b, i, min(n - 1, i + 12))
                    for j, bb in pr.items():
                        if j != i:
                            boxes[j].append(bb)
    for tr in seg.get("tracked", []):
        ref = min(n - 1, max(0, int(round((tr["t"] - t0) * FPS))))
        lo = int(round((tr.get("t0", seg["a"]) - t0) * FPS))
        hi = int(round((tr.get("t1", seg["b"]) - t0) * FPS))
        lo, hi = max(0, min(lo, ref)), min(n - 1, max(hi, ref))
        for j, bb in track_boxes.propagate(gray, ref, tr["box"], lo, hi).items():
            boxes[j].append(bb)
    for keys in seg.get("keyed", []):
        for (ta, *ba), (tb, *bb) in zip(keys[:-1], keys[1:]):
            ia, ib = int(round((ta - t0) * FPS)), int(round((tb - t0) * FPS))
            for i in range(max(0, ia), min(n - 1, ib) + 1):
                w = 0.0 if ib == ia else (i - ia) / (ib - ia)
                boxes[i].append([u + w * (v - u) for u, v in zip(ba, bb)])
        if len(keys) == 1:
            ta, *ba = keys[0]
            i = int(round((ta - t0) * FPS))
            if 0 <= i < n:
                boxes[i].append(ba)
    for ta, tb, *bb in seg.get("static", []):
        ia, ib = int(round((ta - t0) * FPS)), int(round((tb - t0) * FPS))
        for i in range(max(0, ia), min(n - 1, ib) + 1):
            boxes[i].append(list(bb))
    return boxes


def draw(f, bxs):
    drawn = []
    for x0, y0, x1, y1 in bxs:
        cx0, cy0 = max(0, int(np.floor(x0)) - PAD), max(0, int(np.floor(y0)) - PAD)
        cx1, cy1 = min(W, int(np.ceil(x1)) + PAD), min(H, int(np.ceil(y1)) + PAD)
        if cx1 > cx0 and cy1 > cy0:
            f[cy0:cy1, cx0:cx1] = 0
            drawn.append([cx0, cy0, cx1 - cx0, cy1 - cy0])
    return drawn


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    out, logd = Path(sys.argv[2]), Path(sys.argv[3])
    crf = sys.argv[4] if len(sys.argv) > 4 else "26"
    only = set(sys.argv[5].split(",")) if len(sys.argv) > 5 and sys.argv[5] else None
    out.mkdir(parents=True, exist_ok=True)
    logd.mkdir(parents=True, exist_ok=True)
    for c in spec:
        if only and c["clip"] not in only and c["id"] not in only:
            continue
        video = ROOT / "data_raw" / c["video"] / f"{c['video']}.mp4"
        dst = out / f"{c['clip']}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-an", "-sn", "-dn", "-c:v", "libx264", "-preset", "slow",
               "-crf", str(crf), "-pix_fmt", "yuv420p", "-bsf:v", "filter_units=remove_types=6",
               "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact",
               "-movflags", "+faststart", str(dst)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        log, k = [], 0
        for si, seg in enumerate(c["segments"]):
            if si > 0:
                for _ in range(GAP):
                    p.stdin.write(np.zeros((H, W, 3), np.uint8).tobytes())
                    log.append(dict(frame=k, seg=None, boxes=[]))
                    k += 1
            frames = decode(video, seg["a"], seg["b"])
            bx = seg_boxes(frames, seg, c.get("anchors"))
            for i, f in enumerate(frames):
                d = draw(f, bx[i])
                log.append(dict(frame=k, seg=si, src_t=round(seg["a"] + i / FPS, 3), boxes=d))
                p.stdin.write(f.tobytes())
                k += 1
        p.stdin.close()
        assert p.wait() == 0
        (logd / f"{c['clip']}_boxes.json").write_text(json.dumps(log))
        print(c["clip"], c["id"], k, "frames", dst.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
