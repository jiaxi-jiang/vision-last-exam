"""Stream a CFC per-location tar from stdin, keep frames of selected clips only.

Frames are decoded, downsampled by an integer factor (area average) and re-saved
as JPEG q95 under <outdir>/<clip>/<frame:04d>.jpg. No paths from the archive are
used for writing except the parsed (validated) clip name and integer frame index.

usage: curl ... | python -I stream_extract.py <outdir> <clips.txt> <factor>
"""
import io
import os
import re
import sys
import tarfile

from PIL import Image

Image.MAX_IMAGE_PIXELS = 20_000_000


def main():
    outdir, clips_txt, factor = sys.argv[1], sys.argv[2], int(sys.argv[3])
    clips = set(l.strip() for l in open(clips_txt) if l.strip())
    pat = re.compile(r"^[a-z]+/([A-Za-z0-9_\-]+)_(\d+)\.jpg$")
    n = kept = 0
    with tarfile.open(fileobj=sys.stdin.buffer, mode="r|*") as tf:
        for m in tf:
            n += 1
            if not m.isfile():
                continue
            mm = pat.match(m.name)
            if not mm or mm.group(1) not in clips:
                continue
            clip, idx = mm.group(1), int(mm.group(2))
            data = tf.extractfile(m).read()
            im = Image.open(io.BytesIO(data)).convert("L")
            if factor > 1:
                im = im.reduce(factor)
            d = os.path.join(outdir, clip)
            os.makedirs(d, exist_ok=True)
            im.save(os.path.join(d, f"{idx:04d}.jpg"), quality=95)
            kept += 1
            if kept % 500 == 0:
                print(f"members={n} kept={kept}", flush=True)
    print(f"done members={n} kept={kept}", flush=True)


if __name__ == "__main__":
    main()
