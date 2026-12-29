import os
import json, random, collections, re
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
C = json.load(open(W + 'work/meta/cands_all.json'))
FAMOUS = ['dürer','durer','rembrandt','goya','piranesi','hogarth','mantegna','schongauer','lucas van leyden','marcantonio','holbein','cranach',
          'picasso','munch','toulouse','gauguin','hokusai','hiroshige','blake','bruegel','callot','canaletto','tiepolo','kollwitz','kirchner','manet','matisse','van gogh','whistler']
random.seed(20261229)
def ok(c):
    a = (c['artist'] or '').lower()
    return not any(f in a for f in FAMOUS)
picked = {}
for cls, n, um in [('engraving', 60, 26), ('etching', 60, 28), ('woodcut', 40, 30)]:
    L = [c for c in C if c['cls'] == cls and c['um_est'] <= um and ok(c)]
    random.shuffle(L)
    byart = collections.OrderedDict()
    for c in L:
        a = (c['artist'] or 'anon').split(',')[0].split('(')[0].strip().lower()
        if a in ('unknown artist', 'anon', '') or a.startswith('unknown') or a.startswith('german 1') or a.startswith('italian 1'):
            a = a + str(c['year'])  # anonymous: allow several
        byart.setdefault(a, c)
    pool = list(byart.values())
    # stratify by century and museum
    strata = collections.defaultdict(list)
    for c in pool:
        try: y = int(c['year'])
        except: y = 0
        strata[(c['museum'], y // 100)].append(c)
    sel = []
    while len(sel) < n and any(strata.values()):
        for k in sorted(strata):
            if strata[k] and len(sel) < n: sel.append(strata[k].pop())
    picked[cls] = sel
    print(cls, len(L), len(pool), collections.Counter((c['museum'], (int(c['year'] or 0)) // 100) for c in sel))
    open(W + f'work/meta/keys_{cls}.txt', 'w').write(','.join(c['key'] for c in sel))
