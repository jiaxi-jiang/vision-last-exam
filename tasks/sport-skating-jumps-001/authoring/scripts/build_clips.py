#!/usr/bin/env python3
"""Cut, mask and encode the per-element clips of the figure-skating jump task.

Usage: python -I build_clips.py <spec.json> <raw_dir> <assets_out_dir> [crf]

spec.json: {"programs": [{"pid": "p1", "source": "<file in raw_dir>", "elements": [
             {"eid": "p1_e1", "t0": <sec>, "t1": <sec>, "gt": ["3Lz", "3T"]}, ...]}, ...],
            "masks_1080p": [[x, y, w, h], ...]}
Times are in seconds of the downloaded 30 fps section (25 fps content with one duplicated
frame in every six). The duplicate is dropped (decimate=cycle=6) to restore the native 25 fps.
Masks are opaque black rectangles in 1920x1080 coordinates, applied to every frame.
Output: <assets_out_dir>/<pid>/<eid-suffix>.mp4, H.264 1280x720 25 fps, no audio, no container metadata,
SEI NAL units (encoder info string) removed.
"""
import json
import subprocess
import sys
from pathlib import Path

PRE_ROLL = 2.0  # decode from t0 - PRE_ROLL so the decimate cycle settles before the kept range


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    raw = Path(sys.argv[2])
    out = Path(sys.argv[3])
    crf = sys.argv[4] if len(sys.argv) > 4 else "29"
    masks = spec["masks_1080p"]
    boxes = ",".join(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=black:t=fill" for x, y, w, h in masks)
    for prog in spec["programs"]:
        src = raw / prog["source"]
        pdir = out / prog["pid"]
        pdir.mkdir(parents=True, exist_ok=True)
        for el in prog["elements"]:
            t0, t1 = float(el["t0"]), float(el["t1"])
            ss = max(0.0, t0 - PRE_ROLL)
            lead = t0 - ss
            dur = t1 - t0
            vf = (f"decimate=cycle=6,setpts=N/25/TB,trim=start={lead:.3f}:duration={dur:.3f},"
                  f"setpts=PTS-STARTPTS,{boxes},scale=1280:720:flags=lanczos,format=yuv420p")
            dst = pdir / (el["eid"].split("_", 1)[1] + ".mp4")
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-i", str(src), "-an", "-sn", "-dn",
                   "-vf", vf, "-r", "25", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
                   "-bsf:v", "filter_units=remove_types=6", "-map_metadata", "-1", "-map_chapters", "-1",
                   "-fflags", "+bitexact", "-flags:v", "+bitexact", "-movflags", "+faststart", str(dst)]
            subprocess.run(cmd, check=True)
            print(dst, f"{dur:.2f}s", dst.stat().st_size)


if __name__ == "__main__":
    main()
