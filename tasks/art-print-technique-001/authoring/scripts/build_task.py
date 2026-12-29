"""Assemble art-print-technique-001 from the rendered crops: assets, gt.json, solve.sh, selection_manifest.json."""
import json, os, random, shutil, sys
import numpy as np
from PIL import Image
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
T = W + 'task/art-print-technique-001/'
SEED = 20261229
SEL = json.load(open(W + 'work/sel/final_selection.json'))
MAN = {(m['key'], m['tile']): m for m in json.load(open(W + 'work/render2/manifest.json'))}
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
GTC = json.load(open(W + 'work/meta/gt_corroboration.json'))
SCALE = json.load(open(W + 'work/sel/scale_methods.json'))
CORRO_OK = {  # same print (same title, artist, date) confirmed by hand from gt_corroboration.json
    'CMA:1952.79': ['1943.3.138'], 'CMA:1930.548': ['1971.11.3'], 'CMA:1996.320': ['1971.63.1.82'],
    'CMA:1997.190': ['1952.8.536'], 'NGA:1980.45.802': ['1932.158'], 'CMA:1960.71': ['1941.7.20', '1943.3.2127'],
    'CMA:1966.6': ['1943.3.925'], 'NGA:1950.1.69': ['1926.459'], 'CMA:1934.145': ['1943.3.1867']}
CORRO_CONFLICT = {'CMA:1971.30': '1942.5.41'}
import csv, glob
csv.field_size_limit(10**9)
DISP = {}
for r in csv.DictReader(open(W + 'data_raw/nga_opendata/objects.csv', encoding='utf-8')):
    DISP['NGA:' + r['accessionnum']] = r['displaydate']
for fn in glob.glob(W + 'data_raw/cma_api/cma_*.json'):
    for r in json.load(open(fn)): DISP['CMA:' + r['accession_number']] = r.get('creation_date')
for sub in ('environment/assets/queries', 'environment/assets/references'):
    shutil.rmtree(T + sub, ignore_errors=True); os.makedirs(T + sub)
def save(src, dst):
    a = np.asarray(Image.open(src).convert('L'))
    Image.fromarray(a, mode='L').save(dst, format='PNG', optimize=True)
def rec(cls, role, k, t, um):
    c = C[k]; m = MAN[(k, t)]
    other = [h for h in GTC[k]['hits'] if h['acc'] in CORRO_OK.get(k, [])]
    return dict(cls=cls, role=role, museum=c['museum'], accession=c['accession'], object_id=c['objectid'], url=c['url'],
                artist=c['artist'], title=c['title'], date_display=DISP.get(k), begin_year=c['year'], medium_catalogued=c['medium'], dimensions_catalogued=c['dims'],
                licence=c['licence'], image_source=c['src'], image_px=[c['W'], c['H']], um_per_px_native=um,
                scale_method=SCALE.get(k, ''), crop_centre_native_px=[m['cx'], m['cy']], native_window_px=m['native_px'],
                second_museum_records=[dict(museum=h['museum'], accession=h['acc'], title=h['title'], medium=h['medium'], url=h['url']) for h in other])
items = []
qs = []
for cls, d in SEL.items():
    k_i = 0
    for k, (um, tiles) in d['ref'].items():
        for t in tiles:
            k_i += 1
            os.makedirs(T + f'environment/assets/references/{cls}', exist_ok=True)
            fn = f'references/{cls}/{cls}_{k_i}.png'
            save(MAN[(k, t)]['file'], T + 'environment/assets/' + fn)
            items.append(dict(file=fn, **rec(cls, 'reference', k, t, um)))
    for k, (um, tiles) in d['query'].items():
        assert len(tiles) == 1
        qs.append((cls, k, tiles[0], um))
random.Random(SEED).shuffle(qs)
labels = {}
for i, (cls, k, t, um) in enumerate(qs, 1):
    qid = f'q{i:02d}'
    save(MAN[(k, t)]['file'], T + f'environment/assets/queries/{qid}.png')
    labels[qid] = cls
    items.append(dict(file=f'queries/{qid}.png', query_id=qid, **rec(cls, 'query', k, t, um)))
os.makedirs(T + 'tests', exist_ok=True); os.makedirs(T + 'solution', exist_ok=True); os.makedirs(T + 'authoring', exist_ok=True)
json.dump({'labels': labels}, open(T + 'tests/gt.json', 'w'), indent=1)
with open(T + 'solution/solve.sh', 'w') as f:
    f.write('#!/usr/bin/env bash\n# Reference oracle: writes the catalogued printmaking technique of each query print.\nset -euo pipefail\n'
            'workspace="${VLE_WORKSPACE_DIR:-/workspace}"\nmkdir -p "$workspace"\ncat <<\'JSON\' > "$workspace/answer.json"\n'
            + json.dumps(labels, separators=(',', ':')) + '\nJSON\n')
os.chmod(T + 'solution/solve.sh', 0o755)
json.dump(dict(seed=SEED, common_scale_um_per_px=35.0, crop_px=512, items=items,
               corroboration_conflicts_excluded=CORRO_CONFLICT), open(T + 'authoring/selection_manifest.json', 'w'), indent=1, ensure_ascii=False)
import collections
print(len(labels), collections.Counter(labels.values()))
print(sum(1 for i in items if i['role'] == 'reference'), 'refs')
