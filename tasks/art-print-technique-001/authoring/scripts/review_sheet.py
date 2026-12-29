import json, sys, os
from PIL import Image, ImageDraw
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
props = json.load(open(W + 'work/meta/proposals.json'))
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
cls = sys.argv[1]; T = 170
keys = sorted([k for k, v in props.items() if v['cls'] == cls])
per = 12
for s in range(0, len(keys), per):
    ks = keys[s:s + per]
    rows = (len(ks) + 1) // 2
    sheet = Image.new('L', (2 * (6 * (T + 4) + 20), rows * (T + 18)), 255); d = ImageDraw.Draw(sheet)
    for j, k in enumerate(ks):
        x0 = (j % 2) * (6 * (T + 4) + 20); y0 = (j // 2) * (T + 18)
        c = C[k]
        d.text((x0, y0), f"[{s + j}] {k} {props[k]['um']}um {(c['artist'] or '')[:24]} {c['year']}", fill=0)
        for t in props[k]['tiles']:
            fn = W + 'work/proposals/' + f"{k.replace(':', '_')}_{t['i']}.png"
            if os.path.exists(fn):
                im = Image.open(fn).resize((T, T)); sheet.paste(im, (x0 + t['i'] * (T + 4), y0 + 14))
                d.text((x0 + t['i'] * (T + 4) + 3, y0 + 16), str(t['i']), fill=255)
    sheet.save(W + f'work/probe/rev_{cls}_{s // per}.png')
    print(W + f'work/probe/rev_{cls}_{s // per}.png', len(ks))
