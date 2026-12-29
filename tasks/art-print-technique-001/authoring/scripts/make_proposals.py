import json, os, sys, io, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import croplib, fetchlib
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
W = croplib.W
S = json.load(open(W + 'work/meta/scale_auto.json'))
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
pool = json.load(open(W + 'work/meta/pool35.json'))
OUT = W + 'work/proposals/'; os.makedirs(OUT, exist_ok=True)
PR = W + 'data_raw/cma_print/'; os.makedirs(PR, exist_ok=True)
random.seed(7)
LIM = {'engraving': 34, 'etching': 34, 'woodcut': 20}
props = json.load(open(W + 'work/meta/proposals.json')) if os.path.exists(W + 'work/meta/proposals.json') else {}
todo = []
if len(sys.argv) > 1:
    for item in sys.argv[1].split(','):
        k, um, cls = item.split('|'); todo.append((cls, k, float(um)))
    pool = {}
for cls, L in pool.items():
    if cls in ('aquatint', 'softground'): continue
    L = list(L); random.shuffle(L)
    if cls in LIM:
        cma = [x for x in L if x[0].startswith('CMA')]; nga = [x for x in L if x[0].startswith('NGA')]
        L = cma + nga[:LIM[cls] - len(cma)]
    for k, um, nm, hyp, e in L: todo.append((cls, k, um))
def bbox_for(k):
    o = S.get(k)
    if o is None or not o.get('best'):
        im = Image.open(croplib.ov_path(k)); return (0, 0, im.width, im.height)
    e, nm, hyp, um = o['best']
    if hyp == 'bbox': return tuple(o['bbox'])
    im = Image.open(croplib.ov_path(k)); return (0, 0, im.width, im.height)
def one(t):
    cls, k, um = t
    c = C[k]
    if k in props: return
    try:
        bb = bbox_for(k)
        pts, P = croplib.propose(c, um, bb, k=6)
        ov = Image.open(croplib.ov_path(k)); sx = c['W'] / ov.width
        Pfull = P  # paper level in overview units (same 8-bit scale)
        n = croplib.SIDE * croplib.S_UM / um  # native px per crop side
        tiles = []
        if c['museum'] == 'CMA':
            fn = PR + k.replace(':', '_') + '.jpg'
            if not os.path.exists(fn):
                open(fn, 'wb').write(fetchlib.http(c['src'].replace('_full.tif', '_print.jpg')))
            big = Image.open(fn).convert('L'); f = big.width / c['W']
        for i, (x, y, cov) in enumerate(pts):
            if c['museum'] == 'NGA':
                im = fetchlib.nga_region(c['src'], int(x - n / 2), int(y - n / 2), int(n), int(n), size='256,256').convert('L')
            else:
                im = big.crop((int((x - n / 2) * f), int((y - n / 2) * f), int((x + n / 2) * f), int((y + n / 2) * f))).resize((256, 256), Image.LANCZOS)
            im.save(OUT + f"{k.replace(':', '_')}_{i}.png")
            tiles.append(dict(i=i, cx=x, cy=y, cov=cov))
        props[k] = dict(cls=cls, um=um, paper_ov=P, bbox=bb, tiles=tiles)
    except Exception as ex:
        print('fail', k, ex)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, todo))
json.dump(props, open(W + 'work/meta/proposals.json', 'w'), indent=0)
print(len(props))
