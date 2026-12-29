#!/usr/bin/env python3
"""Cut, (optionally) mask and encode the per-bout clips of the sumo kimarite task.

Usage: python -I build_clips.py <clip_spec.json> <raw_root> <assets_clips_dir> [crf]

clip_spec.json: {"masks_1080p": [[x, y, w, h], ...],
                 "bouts": [{"bid": "b01", "video_id": "...", "t0": <sec>, "t1": <sec>, ...}, ...]}
Times are seconds of the downloaded 1080p video (raw_root/yt_<id>/<id>.mp4, 29.97 fps progressive,
no duplicated frames, so the native frame rate is kept). Masks are opaque black rectangles in
1920x1080 coordinates applied to every frame (none if the list is empty).
Output: <assets_clips_dir>/<bid>.mp4, H.264 1280x720 at the source frame rate (30000/1001), no audio,
no container metadata, SEI NAL units (encoder info string) removed.
"""
import json
import subprocess
import sys
from pathlib import Path


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    raw = Path(sys.argv[2])
    out = Path(sys.argv[3])
    crf = sys.argv[4] if len(sys.argv) > 4 else "29"
    out.mkdir(parents=True, exist_ok=True)
    boxes = "".join(f",drawbox=x={x}:y={y}:w={w}:h={h}:color=black:t=fill" for x, y, w, h in spec.get("masks_1080p", []))
    total = 0
    for b in spec["bouts"]:
        src = raw / f"yt_{b['video_id']}" / f"{b['video_id']}.mp4"
        t0, t1 = float(b["t0"]), float(b["t1"])
        ss = max(0.0, t0 - 3.0)
        vf = (f"trim=start={t0 - ss:.3f}:duration={t1 - t0:.3f},setpts=PTS-STARTPTS{boxes},"
              f"scale=1280:720:flags=lanczos,format=yuv420p")
        dst = out / f"{b['bid']}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", str(src), "-an", "-sn", "-dn",
               "-vf", vf, "-r", "30000/1001", "-c:v", "libx264", "-preset", "veryslow", "-crf", str(crf),
               "-bsf:v", "filter_units=remove_types=6", "-map_metadata", "-1", "-map_chapters", "-1",
               "-fflags", "+bitexact", "-flags:v", "+bitexact", "-movflags", "+faststart", str(dst)]
        subprocess.run(cmd, check=True)
        total += dst.stat().st_size
        print(dst.name, f"{t1 - t0:.2f}s", dst.stat().st_size)
    print("total bytes", total, f"{total / 2**20:.2f} MiB")


if __name__ == "__main__":
    main()
