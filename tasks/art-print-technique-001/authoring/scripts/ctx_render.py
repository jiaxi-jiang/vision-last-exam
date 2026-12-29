"""Render a 1024x1024 context window at 35 um/px around a proposal tile, with a 128-px grid, to choose crop offsets."""
import os
import json, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import croplib
from PIL import Image, ImageDraw
W = croplib.W
PROPS = json.load(open(W + 'work/meta/proposals.json'))
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
for item in sys.argv[1].split(','):
    k, t, um = item.split('|'); t = int(t); um = float(um)
    tile = [x for x in PROPS[k]['tiles'] if x['i'] == t][0]
    a = croplib.render(C[k], um, tile['cx'], tile['cy'], 1.0, side=1024)  # paper=1 -> raw scaled; renormalise below
    a = a.astype(np.float32)
    im = Image.fromarray(a.astype(np.uint8))
    raw = croplib.fetch_native(C[k], tile['cx'] - 1024 * 35 / um / 2 - 1, tile['cy'] - 1024 * 35 / um / 2 - 1, int(1024 * 35 / um) + 2, int(1024 * 35 / um) + 2)
    raw = raw * 235.0 / np.percentile(raw, 99.5)
    im = Image.fromarray(np.clip(raw, 0, 255).astype(np.float32), mode='F').resize((1024, 1024), Image.LANCZOS).convert('L').convert('RGB')
    d = ImageDraw.Draw(im)
    for g in range(0, 1025, 128):
        d.line([(g, 0), (g, 1024)], fill=(255, 0, 0)); d.line([(0, g), (1024, g)], fill=(255, 0, 0))
        d.text((g + 2, 2), str(g - 512), fill=(255, 0, 0)); d.text((2, g + 2), str(g - 512), fill=(255, 0, 0))
    d.rectangle([256, 256, 768, 768], outline=(0, 160, 255), width=2)
    im.save(W + f"work/review/ctx_{k.replace(':', '_')}_{t}.png")
