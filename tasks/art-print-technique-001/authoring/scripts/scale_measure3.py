"""Scale from paper-sheet bbox (sheet vs photo background) or full photo, checked on both axes."""
import os
import json, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
def ovp(k): return W + 'data_raw/overviews/' + k.replace(':', '_').replace('/', '-') + '.jpg'
def sheet_bbox(a):
    h, w, _ = a.shape
    lum = a.mean(2)
    bw = max(2, int(0.006 * min(h, w)))
    border = np.concatenate([a[:bw].reshape(-1, 3), a[-bw:].reshape(-1, 3), a[:, :bw].reshape(-1, 3), a[:, -bw:].reshape(-1, 3)])
    bcol = np.median(border, 0)
    cen = a[int(.25 * h):int(.75 * h), int(.25 * w):int(.75 * w)].reshape(-1, 3)
    cl = cen.mean(1); pcol = np.median(cen[cl >= np.percentile(cl, 85)], 0)
    if np.linalg.norm(bcol - pcol) < 28:
        return None, bcol, pcol
    dist = np.linalg.norm(a - bcol, axis=2)
    bgc = dist < max(18, 0.45 * np.linalg.norm(bcol - pcol))
    lab, n = ndimage.label(bgc)
    edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge_labels))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=2)
    lab2, n2 = ndimage.label(fg)
    if n2 == 0: return None, bcol, pcol
    sizes = ndimage.sum(fg, lab2, range(1, n2 + 1)); big = 1 + int(np.argmax(sizes))
    ys, xs = np.where(lab2 == big)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1), bcol, pcol
def measure(k):
    c = C[k]; a = np.asarray(Image.open(ovp(k)).convert('RGB'), float)
    h, w, _ = a.shape; sx = c['W'] / w; sy = c['H'] / h
    bb, bcol, pcol = sheet_bbox(a)
    hyps = []
    rects = []
    if bb: rects.append(('sheetbox', bb))
    # ink bbox: dark pixels relative to paper, robust percentiles of their coordinates
    lum = a.mean(2); P = np.percentile(lum[int(.2*h):int(.8*h), int(.2*w):int(.8*w)], 97)
    ink = lum < 0.6 * P
    if bb is not None:
        m = np.zeros_like(ink); l0, t0, r0, b0 = bb; m[t0+3:b0-3, l0+3:r0-3] = True; ink &= m
    ink = ndimage.binary_opening(ink, iterations=1)
    cols = np.where(ink.mean(0) > 0.04)[0]; rows_ = np.where(ink.mean(1) > 0.04)[0]
    if len(cols) > 10 and len(rows_) > 10:
        rects.append(('inkbox', (int(cols.min()), int(rows_.min()), int(cols.max()) + 1, int(rows_.max()) + 1)))
    rects.append(('photo', (0, 0, w, h)))
    for rn, (l, t, r, b) in rects:
        pw = (r - l) * sx; ph = (b - t) * sy
        for dn in ('sheet', 'plate', 'image_dims'):
            d = c.get(dn)
            if not d: continue
            hmm, wmm = d
            for rot in (0, 1):
                ww, hh = (wmm, hmm) if rot == 0 else (hmm, wmm)
                ux = ww * 1000 / pw; uy = hh * 1000 / ph
                hyps.append(dict(rect=rn, box=(l, t, r, b), dim=dn, rot=rot, um=(ux + uy) / 2, agree=abs(np.log(ux / uy))))
    hyps.sort(key=lambda x: x['agree'])
    return hyps, bb
if __name__ == '__main__':
    keys = sys.argv[2].split(',')
    out = {}; tiles = []
    for k in keys:
        hyps, bb = measure(k)
        ok = [x for x in hyps if x['agree'] < 0.02]
        best = ok[0] if ok else None
        out[k] = dict(best=best, sheetbox=bb, top=hyps[:4])
        im = Image.open(ovp(k)).convert('RGB'); d = ImageDraw.Draw(im)
        if best: d.rectangle(best['box'], outline=(255, 0, 0), width=5)
        if bb: d.rectangle(bb, outline=(0, 200, 0), width=2)
        im.thumbnail((400, 400))
        dd = ImageDraw.Draw(im); dd.rectangle((0, 0, 400, 24), fill=(255, 255, 255))
        dd.text((2, 0), k, fill=(0, 0, 0))
        dd.text((2, 11), (f"{best['rect']}/{best['dim']} {best['um']:.1f} a{best['agree']:.3f}" if best else 'NONE') + f" | {(C[k]['dims'] or '')[:40]}", fill=(200, 0, 0))
        tiles.append(im)
    cols = 5; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 405, rows * 405), 'white')
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 405, (i // cols) * 405))
    sheet.save(sys.argv[1]); json.dump(out, open(sys.argv[1] + '.json', 'w'), indent=0)
    for k in keys:
        b = out[k]['best']; print(k, (b['rect'], b['dim'], round(b['um'], 1), round(b['agree'], 3)) if b else None)
