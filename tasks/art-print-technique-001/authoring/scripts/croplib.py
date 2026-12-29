import json, os, io, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetchlib, tiffrange
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
S_UM = 35.0     # common scale, micrometres per output pixel
SIDE = 512      # output crop side (px)
def ov_path(key): return W + 'data_raw/overviews/' + key.replace(':', '_').replace('/', '-') + '.jpg'
def gray(a):
    a = np.asarray(a, np.float32)
    if a.ndim == 3: a = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    return a
_tiffinfo = {}
def fetch_native(c, x, y, w, h):
    """Return float32 gray array of native region (x,y,w,h in full-res px)."""
    x = max(0, int(x)); y = max(0, int(y)); w = int(min(w, c['W'] - x)); h = int(min(h, c['H'] - y))
    if c['museum'] == 'NGA':
        im = fetchlib.nga_region(c['src'], x, y, w, h)
        if im.size != (w, h): raise IOError(f'size mismatch {im.size} vs {(w, h)}')
        return gray(im.convert('RGB'))
    elif c['museum'] == 'CMA':
        u = c['src']
        if u not in _tiffinfo: _tiffinfo[u] = tiffrange.header(u)
        info = _tiffinfo[u]
        if (info['W'], info['H']) != (c['W'], c['H']): raise IOError('tiff size mismatch')
        a = tiffrange.region(u, info, x, y, w, h)
        if a.dtype == np.uint16: a = (a / 257.0)
        if a.shape[2] == 1: return a[..., 0].astype(np.float32)
        return gray(a[..., :3])
def render(c, um_native, cx, cy, paper, side=SIDE, s_um=S_UM):
    """cx,cy: centre in full-res px. Returns uint8 array side x side at s_um."""
    n = int(np.ceil(side * s_um / um_native)) + 2
    a = fetch_native(c, cx - n / 2, cy - n / 2, n, n)
    a = np.clip(a * (235.0 / paper), 0, 255)
    im = Image.fromarray(a.astype(np.float32), mode='F')
    out = side * a.shape[1] / n * 1.0
    im = im.resize((int(round(a.shape[1] * um_native / s_um)), int(round(a.shape[0] * um_native / s_um))), Image.LANCZOS)
    b = np.asarray(im)
    oy = (b.shape[0] - side) // 2; ox = (b.shape[1] - side) // 2
    b = b[oy:oy + side, ox:ox + side]
    if b.shape != (side, side): raise IOError(f'crop too small {b.shape}')
    return np.clip(np.round(b), 0, 255).astype(np.uint8)
def paper_level(c, bbox=None):
    g = gray(Image.open(ov_path(c['key'])).convert('RGB'))
    if bbox:
        l, t, r, b = bbox; g = g[t:b, l:r]
    return float(np.percentile(g, 97))
def propose(c, um_native, bbox, k=6, seed=0):
    """Propose k window centres (full-res px) inside bbox (overview px), scored by local edge density."""
    ov = Image.open(ov_path(c['key'])).convert('RGB'); g = gray(ov)
    sx = c['W'] / ov.width
    l, t, r, b = bbox
    P = np.percentile(g[t:b, l:r], 97)
    gm = np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1))
    side_ov = SIDE * S_UM / um_native / sx
    hs = side_ov / 2
    dens = ndimage.uniform_filter(gm, max(3, int(side_ov)))
    dark = ndimage.uniform_filter((g < 0.8 * P).astype(np.float32), max(3, int(side_ov)))
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    m = (xx > l + hs + 0.03 * (r - l)) & (xx < r - hs - 0.03 * (r - l)) & (yy > t + hs + 0.06 * (b - t)) & (yy < b - hs - 0.14 * (b - t))
    score = np.where(m & (dark > 0.08), dens, -1)
    pts = []
    sc = score.copy()
    for i in range(k):
        j = np.argmax(sc)
        if sc.flat[j] < 0: break
        y, x = divmod(j, sc.shape[1])
        pts.append((float(x * sx), float(y * sx), float(dark[y, x])))
        sc[max(0, int(y - 1.05 * side_ov)):int(y + 1.05 * side_ov), max(0, int(x - 1.05 * side_ov)):int(x + 1.05 * side_ov)] = -1
    return pts, float(P)
