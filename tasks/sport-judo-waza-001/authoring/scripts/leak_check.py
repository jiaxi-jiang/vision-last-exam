#!/usr/bin/env python3
"""Automated text-leak check of the final clips (what the solver sees).

Usage: leak_check.py <clips_dir> <meta.json> <clip_map.json> <out.json> <crops.jpg> [every=2]

Every `every`-th frame of every clip is OCRed with tesseract (--psm 11, frame 1280x720 and a 1.5x
upscale). Words are matched against:
  * names: family and given names (>= 4 letters) of all athletes in the selected contests
    (edit distance <= 1 for >= 6 letters, exact otherwise);
  * codes: the country codes of all athletes in the selected contests (exact, upper case);
  * score words: IPPON, WAZA, YUKO, SHIDO, HANSOKU, OSAEKOMI, MATE, SONOMAMA;
  * round words: FINAL, SEMI, QUARTER, REPECHAGE, BRONZE, ROUND;
  * technique words: every hyphen-separated part (>= 4 letters) of the 68 technique names,
    e.g. UCHI, MATA, SEOI, GOSHI, GARI, GAESHI, GURUMA, OTOSHI, NAGE, ASHI, SUTEMI;
  * patterns: a contest clock (m:ss) and a weight class (-81 kg).
Every hit is written to <out.json> and cut out (with context) into <crops.jpg> for visual review.
"""
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_clips import lev  # noqa: E402

SCORE = {"IPPON", "WAZA", "YUKO", "SHIDO", "HANSOKU", "OSAEKOMI", "SONOMAMA"}
ROUND = {"FINAL", "SEMI", "QUARTER", "REPECHAGE", "BRONZE", "ROUND"}
CLOCK = re.compile(r"^\d:[0-5]\d$")
WEIGHT = re.compile(r"^[-+]\d{2,3}(kg)?$", re.I)


def ocr(img, td, tag):
    fp = Path(td) / f"{tag}.png"
    cv2.imwrite(str(fp), img)
    out = subprocess.run(["tesseract", str(fp), "-", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines()[1:]:
        w = line.split("\t")
        if len(w) > 11 and w[11].strip() and float(w[10]) > 30:
            res.append((w[11].strip(), int(w[6]), int(w[7]), int(w[8]), int(w[9]), float(w[10])))
    return res


def main():
    clips, meta, cmap = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), json.loads(Path(sys.argv[3]).read_text())
    out, crops = Path(sys.argv[4]), Path(sys.argv[5])
    every = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    names, codes = set(), set()
    for m in meta.values():
        for full in (m["white"], m["blue"]):
            for t in full.replace("-", " ").split():
                if len(t) >= 4:
                    names.add(t.upper())
        codes |= {m["country_white"], m["country_blue"]}
    vocab = json.loads((Path(sys.argv[1]).parent / "vocabulary.json").read_text())
    tech = {p.upper() for v in vocab for p in v["code"].split("-") if len(p) >= 4}

    def classify(word):
        letters = "".join(ch for ch in word if ch.isalnum())
        up = letters.upper()
        if letters.isalpha() and letters.isupper() and up in codes:
            return "code"
        if len(up) >= 4 and letters.isalpha():
            for nm in names:
                if (len(nm) >= 6 and lev(up, nm) <= 1) or up == nm:
                    return "name"
            if up in SCORE:
                return "score"
            if up in ROUND:
                return "round"
            if up in tech:
                return "technique"
        if CLOCK.match(word.strip(".,;")):
            return "clock"
        if WEIGHT.match(word.replace(" ", "")):
            return "weight"
        return None

    hits = []
    tiles = []
    for clip in sorted(cmap):
        v = clips / f"{clip}.mp4"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(v), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                             capture_output=True, check=True).stdout
        n = len(raw) // (1280 * 720 * 3)
        fr = np.frombuffer(raw[: n * 1280 * 720 * 3], np.uint8).reshape(n, 720, 1280, 3)
        idx = [i for i in range(0, n, every) if fr[i].max() > 0]
        with tempfile.TemporaryDirectory() as td:
            def job(i):
                f = fr[i]
                r = [(w, x, y, ww, hh, c, 1.0) for w, x, y, ww, hh, c in ocr(f, td, f"a{i}")]
                big = cv2.resize(f, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
                r += [(w, x / 1.5, y / 1.5, ww / 1.5, hh / 1.5, c, 1.5) for w, x, y, ww, hh, c in ocr(big, td, f"b{i}")]
                return i, r
            with ThreadPoolExecutor(12) as ex:
                for i, words in ex.map(job, idx):
                    for w, x, y, ww, hh, c, sc in words:
                        k = classify(w)
                        if k:
                            hits.append(dict(clip=clip, frame=i, word=w, kind=k, box=[int(x), int(y), int(ww), int(hh)], conf=round(c, 1), scale=sc))
                            x0, y0 = max(0, int(x - 2 * hh)), max(0, int(y - 2 * hh))
                            x1, y1 = min(1280, int(x + ww + 2 * hh)), min(720, int(y + 3 * hh))
                            crop = fr[i][y0:y1, x0:x1].copy()
                            crop = cv2.resize(crop, (240, max(40, int(240 * crop.shape[0] / max(1, crop.shape[1])))))[:120]
                            pad = np.zeros((140, 240, 3), np.uint8)
                            pad[20:20 + crop.shape[0]] = crop
                            cv2.putText(pad, f"{clip} f{i} {k}:{w[:12]}", (2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
                            tiles.append(pad)
        print(clip, n, "frames,", sum(1 for h in hits if h["clip"] == clip), "hits", flush=True)
    out.write_text(json.dumps(dict(every=every, n_hits=len(hits), hits=hits), indent=1))
    if tiles:
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(str(crops), np.concatenate([np.concatenate(tiles[r:r + 8], 1) for r in range(0, len(tiles), 8)], 0))


if __name__ == "__main__":
    main()
