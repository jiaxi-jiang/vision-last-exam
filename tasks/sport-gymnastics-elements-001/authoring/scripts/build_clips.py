#!/usr/bin/env python3
"""Cut, mask and encode the clips of the gymnastics element task.

Usage: python -I build_clips.py <clip_spec.json> <prov_dir> <clips_out_dir> <log_dir> [crf]

Input per clip: the provisional review clip <prov_dir>/<tag>.mp4 (1280x720, native fps, cut from the
1080p YouTube section with ffmpeg -ss, libx264 CRF 20, no audio). Frames frame_a..frame_b (inclusive)
are kept. Two kinds of opaque black masks are drawn:
  * static_masks: [x, y, w, h] in 1280x720, on every frame (broadcaster logo bugs);
  * tracked_boxes: in-scene arena displays that show the gymnast's name; the box given at frame `ref`
    is propagated to every frame by track_boxes.track (LK optical flow + RANSAC similarity), padded
    by PAD px, and blacked out wherever it intersects the frame;
  * keyframed_boxes: for whip pans where flow tracking is unreliable, boxes [frame, x0, y0, x1, y1] read
    off the review frames, linearly interpolated between keys (not drawn outside the key range), padded.
Output: <clips_out_dir>/<clip>.mp4, H.264 yuv420p 1280x720 at the native fps (25 or 30), no audio,
no container metadata, SEI NAL units removed. <log_dir>/<clip>_boxes.json logs every drawn box.
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import track_boxes  # noqa: E402

PAD = 10


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    prov, out, logd = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    crf = sys.argv[5] if len(sys.argv) > 5 else "27"
    out.mkdir(parents=True, exist_ok=True)
    logd.mkdir(parents=True, exist_ok=True)
    for c in spec:
        small, col = track_boxes.load_small(prov / f"{c['tag']}.mp4")
        tracks = [track_boxes.track(small, tb["ref"], tb["box"]) for tb in c["tracked_boxes"]]
        a, b = c["frame_a"], c["frame_b"]
        assert 0 <= a < b < len(col), (c["clip"], a, b, len(col))
        dst = out / f"{c['clip']}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720",
               "-r", str(c["fps"]), "-i", "-", "-an", "-sn", "-dn", "-c:v", "libx264", "-preset", "slow",
               "-crf", str(crf), "-pix_fmt", "yuv420p", "-bsf:v", "filter_units=remove_types=6",
               "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact",
               "-movflags", "+faststart", str(dst)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        log = []
        for i in range(a, b + 1):
            f = col[i].copy()
            assert f.shape == (720, 1280, 3)
            drawn = []
            for x, y, w, h in c["static_masks"]:
                f[y:y + h, x:x + w] = 0
                drawn.append([x, y, w, h])
            for tr in tracks:
                x0, y0, x1, y1 = tr[i]
                x0, y0 = int(np.floor(x0)) - PAD, int(np.floor(y0)) - PAD
                x1, y1 = int(np.ceil(x1)) + PAD, int(np.ceil(y1)) + PAD
                cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(1280, x1), min(720, y1)
                if cx1 > cx0 and cy1 > cy0:
                    f[cy0:cy1, cx0:cx1] = 0
                    drawn.append([cx0, cy0, cx1 - cx0, cy1 - cy0])
            for keys in c.get("keyframed_boxes", []):
                for (fa, *ba), (fb, *bb) in zip(keys[:-1], keys[1:]):
                    if fa <= i <= fb:
                        w = (i - fa) / (fb - fa)
                        x0, y0, x1, y1 = [u + w * (v - u) for u, v in zip(ba, bb)]
                        cx0, cy0 = max(0, int(x0) - PAD), max(0, int(y0) - PAD)
                        cx1, cy1 = min(1280, int(x1) + PAD), min(720, int(y1) + PAD)
                        if cx1 > cx0 and cy1 > cy0:
                            f[cy0:cy1, cx0:cx1] = 0
                            drawn.append([cx0, cy0, cx1 - cx0, cy1 - cy0])
                        break
            log.append(dict(frame=i - a, boxes=drawn))
            p.stdin.write(f.tobytes())
        p.stdin.close()
        assert p.wait() == 0
        (logd / f"{c['clip']}_boxes.json").write_text(json.dumps(log))
        print(c["clip"], c["tag"], b - a + 1, "frames", dst.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
