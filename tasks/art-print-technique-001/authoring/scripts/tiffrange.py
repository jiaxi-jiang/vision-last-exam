"""Read a rectangular region from a remote uncompressed (striped) TIFF using HTTP range requests.
Untrusted data: parses headers only with struct; never executes downloaded content."""
import os
import struct, urllib.request, time, numpy as np
UA = "Mozilla/5.0 (compatible; research-client/1.0)"

def get(url, a, b, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Range': f'bytes={a}-{b}'})
            with urllib.request.urlopen(req, timeout=180) as r:
                if r.status != 206:
                    raise IOError(f'status {r.status}')
                data = r.read()
            if len(data) != b - a + 1:
                raise IOError('short read')
            return data
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))

TYPES = {1: ('B', 1), 2: ('c', 1), 3: ('H', 2), 4: ('I', 4), 5: ('II', 8), 16: ('Q', 8)}

def header(url):
    h = get(url, 0, 65535)
    bo = {b'II': '<', b'MM': '>'}[h[:2]]
    magic = struct.unpack(bo + 'H', h[2:4])[0]
    if magic != 42: raise ValueError('not classic TIFF')
    off = struct.unpack(bo + 'I', h[4:8])[0]
    if off + 2 > len(h):
        blk = get(url, off, off + 65535); base = off
    else:
        blk = h; base = 0
    n = struct.unpack(bo + 'H', blk[off - base:off - base + 2])[0]
    tags = {}
    for i in range(n):
        e = blk[off - base + 2 + 12 * i: off - base + 14 + 12 * i]
        tag, typ, cnt = struct.unpack(bo + 'HHI', e[:8])
        if typ not in TYPES: continue
        fmt, sz = TYPES[typ]
        if typ == 5: continue
        total = sz * cnt
        if total <= 4:
            vals = struct.unpack(bo + fmt * cnt, e[8:8 + total])
        else:
            voff = struct.unpack(bo + 'I', e[8:12])[0]
            if voff + total <= len(h):
                raw = h[voff:voff + total]
            else:
                raw = get(url, voff, voff + total - 1)
            vals = struct.unpack(bo + fmt * cnt, raw) if typ != 2 else (raw,)
        tags[tag] = vals
    W = tags[256][0]; H = tags[257][0]
    info = dict(W=W, H=H, bps=tags.get(258), comp=tags.get(259, (1,))[0], photo=tags.get(262, (2,))[0],
                spp=tags.get(277, (1,))[0], rps=tags.get(278, (H,))[0], planar=tags.get(284, (1,))[0],
                strip_off=tags.get(273), strip_cnt=tags.get(279), tiled=322 in tags, bo=bo,
                icc=34675 in tags, pred=tags.get(317, (1,))[0])
    return info

def _strip_tiff(info, data, nrows):
    """Wrap one compressed strip in a minimal little-endian TIFF so Pillow can decode it."""
    bps = info['bps']; spp = info['spp']
    ents = []
    def ent(tag, typ, cnt, val): ents.append((tag, typ, cnt, val))
    nt = 11
    ifd_off = 8; ifd_len = 2 + 12 * nt + 4
    bps_off = ifd_off + ifd_len; data_off = bps_off + 2 * spp
    ent(256, 4, 1, info['W']); ent(257, 4, 1, nrows)
    ent(258, 3, spp, bps_off if spp > 2 else bps[0]); ent(259, 3, 1, info['comp'])
    ent(262, 3, 1, info['photo']); ent(273, 4, 1, data_off); ent(277, 3, 1, spp)
    ent(278, 4, 1, nrows); ent(279, 4, 1, len(data)); ent(284, 3, 1, 1); ent(317, 3, 1, info['pred'])
    b = bytearray(b'II*\x00' + struct.pack('<I', ifd_off) + struct.pack('<H', nt))
    for tag, typ, cnt, val in ents:
        b += struct.pack('<HHI', tag, typ, cnt) + (struct.pack('<HH', val, 0) if typ == 3 and not (tag == 258 and spp > 2) else struct.pack('<I', val))
    b += struct.pack('<I', 0) + struct.pack('<' + 'H' * spp, *bps[:spp]) + data
    return bytes(b)

def region_compressed(url, info, x0, y0, w, h):
    import io
    from PIL import Image
    assert not info['tiled'] and info['planar'] == 1 and info['comp'] in (5, 8, 32946)
    rps = info['rps']; offs = info['strip_off']; cnts = info['strip_cnt']
    spp = info['spp']
    out = np.zeros((h, w, spp), dtype=np.uint8)
    s0 = y0 // rps; s1 = (y0 + h - 1) // rps
    a = offs[s0]; bend = offs[s1] + cnts[s1] - 1
    blob = get(url, a, bend)
    for s in range(s0, s1 + 1):
        nrows = min(rps, info['H'] - s * rps)
        d = blob[offs[s] - a: offs[s] - a + cnts[s]]
        im = Image.open(io.BytesIO(_strip_tiff(info, d, nrows))); im.load()
        arr = np.asarray(im)
        if arr.ndim == 2: arr = arr[..., None]
        ys = max(y0, s * rps); ye = min(y0 + h, s * rps + nrows)
        out[ys - y0:ye - y0] = arr[ys - s * rps:ye - s * rps, x0:x0 + w]
    return out

def region(url, info, x0, y0, w, h):
    if info['comp'] != 1: return region_compressed(url, info, x0, y0, w, h)
    assert info['comp'] == 1 and not info['tiled'] and info['planar'] == 1
    bps = info['bps'][0]; spp = info['spp']
    assert bps in (8, 16)
    bpp = spp * bps // 8
    rowb = info['W'] * bpp
    rps = info['rps']; offs = info['strip_off']
    rows = []
    # group rows into contiguous byte runs
    y = y0
    out = np.zeros((h, w, spp), dtype=np.uint8 if bps == 8 else np.uint16)
    while y < y0 + h:
        s = y // rps
        yend = min(y0 + h, (s + 1) * rps)
        a = offs[s] + (y - s * rps) * rowb
        b = offs[s] + (yend - s * rps) * rowb - 1
        # extend over following strips if contiguous
        while yend < y0 + h:
            s2 = yend // rps
            if offs[s2] != b + 1: break
            yend2 = min(y0 + h, (s2 + 1) * rps)
            b = offs[s2] + (yend2 - s2 * rps) * rowb - 1
            yend = yend2
        data = get(url, a, b)
        arr = np.frombuffer(data, dtype=np.uint8 if bps == 8 else (info['bo'] + 'u2')).reshape(yend - y, info['W'], spp)
        out[y - y0:yend - y0] = arr[:, x0:x0 + w]
        y = yend
    return out

if __name__ == '__main__':
    import sys
    info = header(sys.argv[1])
    print({k: (v if not isinstance(v, tuple) or len(v) < 6 else f'{len(v)} vals') for k, v in info.items()})
