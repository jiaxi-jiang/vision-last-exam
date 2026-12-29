"""Render every selected crop at the common scale (35 um/px, 512x512, 8-bit gray).
Pipeline: native full-resolution region -> luminance -> Lanczos downsample to 35 um/px -> centre 512 crop
-> linear stretch so the 0.5th / 99.5th percentiles map to 20 / 235."""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import croplib
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
W = croplib.W
SEL = json.load(open(W + 'work/sel/final_selection.json'))
PROPS = json.load(open(W + 'work/meta/proposals.json'))
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
OUT = W + 'work/render2/'; os.makedirs(OUT, exist_ok=True)
override = json.load(open(W + 'work/sel/centre_override.json'))
LO, HI = 20.0, 235.0
jobs = []
for cls, d in SEL.items():
    for role in ('ref', 'query'):
        for k, (um, tiles) in d[role].items():
            for t in tiles: jobs.append((cls, role, k, um, t))
def one(j):
    cls, role, k, um, t = j
    fn = OUT + f"{k.replace(':', '_')}_{t}.png"
    c = C[k]
    tile = [x for x in PROPS[k]['tiles'] if x['i'] == t][0]
    cx, cy = override.get(f"{k}_{t}", (tile['cx'], tile['cy']))
    n = int(np.ceil(croplib.SIDE * croplib.S_UM / um)) + 2
    rec = dict(cls=cls, role=role, key=k, tile=t, um=um, cx=round(cx, 1), cy=round(cy, 1), native_px=n, file=fn)
    if os.path.exists(fn): return rec
    nat = croplib.fetch_native(c, cx - n / 2, cy - n / 2, n, n)
    im = Image.fromarray(nat.astype(np.float32), mode='F')
    im = im.resize((int(round(nat.shape[1] * um / croplib.S_UM)), int(round(nat.shape[0] * um / croplib.S_UM))), Image.LANCZOS)
    b = np.asarray(im); oy = (b.shape[0] - croplib.SIDE) // 2; ox = (b.shape[1] - croplib.SIDE) // 2
    b = b[oy:oy + croplib.SIDE, ox:ox + croplib.SIDE]
    assert b.shape == (croplib.SIDE, croplib.SIDE), (k, t, b.shape)
    p0, p1 = np.percentile(b, [0.5, 99.5])
    out = LO + (b - p0) * (HI - LO) / max(1e-3, p1 - p0)
    Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), mode='L').save(fn)
    return rec
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, jobs))
json.dump(res, open(OUT + 'manifest.json', 'w'), indent=0)
print(len(res))
