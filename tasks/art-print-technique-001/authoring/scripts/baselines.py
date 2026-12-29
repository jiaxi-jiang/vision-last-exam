"""Prior baselines and trivial-feature / museum-cue checks for art-print-technique-001.
Solver-side baselines use only the labelled references; the pooled checks (leave-one-print-out over all
98 crops) are authoring audits of how far simple features separate the classes or the two museums."""
import os
import json, sys, itertools, collections, warnings
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.feature import local_binary_pattern
from skimage.filters import threshold_otsu
from skimage.morphology import skeletonize
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.pipeline import make_pipeline
warnings.filterwarnings('ignore')
T = sys.argv[1].rstrip('/') + '/'
man = json.load(open(T + 'authoring/selection_manifest.json'))['items']
gt = json.load(open(T + 'tests/gt.json'))['labels']
A = T + 'environment/assets/'
def feats(path):
    a = np.asarray(Image.open(path), np.float32)
    f = {}
    f['mean'] = [a.mean()]; f['std'] = [a.std()]
    f['hist'] = list(np.histogram(a, 32, (0, 256))[0] / a.size)
    gx = ndimage.sobel(a, 1); gy = ndimage.sobel(a, 0); g = np.hypot(gx, gy)
    f['grad'] = [g.mean(), g.std(), np.percentile(g, 50), np.percentile(g, 90), (g > 100).mean()]
    ang = (np.arctan2(gy, gx) % np.pi); h = np.histogram(ang, 8, (0, np.pi), weights=g)[0]; f['orient'] = list(np.sort(h / h.sum())[::-1])
    F = np.abs(np.fft.fftshift(np.fft.fft2(a - a.mean()))) ** 2
    yy, xx = np.indices(F.shape); r = np.hypot(yy - 256, xx - 256)
    edges = np.geomspace(2, 256, 17); rad = [np.log(F[(r >= edges[i]) & (r < edges[i + 1])].mean() + 1) for i in range(16)]
    rad = np.array(rad); f['fft'] = list(rad - rad.mean())
    b = a < threshold_otsu(a); f['dark'] = [b.mean()]; f['linedens'] = [skeletonize(b).mean()]
    f['lbp'] = []
    for R in (1, 3):
        l = local_binary_pattern(a.astype(np.uint8), 8, R, 'uniform'); f['lbp'] += list(np.bincount(l.astype(int).ravel(), minlength=10) / l.size)
    return f
recs = []
for it in man:
    recs.append(dict(file=it['file'], cls=it['cls'], role=it['role'], museum=it['museum'], key=it['museum'] + ':' + it['accession'], qid=it.get('query_id'), f=feats(A + it['file'])))
GROUPS = ['mean', 'std', 'hist', 'grad', 'orient', 'fft', 'dark', 'linedens', 'lbp']
def X(rs, groups): return np.array([sum((r['f'][g] for g in groups), []) for r in rs])
refs = [r for r in recs if r['role'] == 'reference']; qry = [r for r in recs if r['role'] == 'query']
yr = [r['cls'] for r in refs]; yq = [r['cls'] for r in qry]
CLF = {'1nn': lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(1)),
       'centroid': lambda: make_pipeline(StandardScaler(), NearestCentroid()),
       'logreg': lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=5000)),
       'linsvm': lambda: make_pipeline(StandardScaler(), LinearSVC(C=0.1, max_iter=20000))}
FEATSETS = {'tone(mean,std)': ['mean', 'std'], 'tone_hist': ['hist'], 'gradient': ['grad', 'orient'], 'tone_hist+gradient': ['hist', 'grad', 'orient'],
            'radial_fft': ['fft'], 'lbp': ['lbp'], 'dark+linedens': ['dark', 'linedens'], 'all': GROUPS}
out = dict(n_queries=len(qry), n_refs=len(refs), class_counts=collections.Counter(yq))
maj = collections.Counter(yq).most_common(1)[0]
out['random_guess'] = dict(expected_correct=len(qry) / 8, p_all_correct=(1 / 8) ** len(qry))
out['majority_class'] = dict(label=maj[0], correct=maj[1], all_correct=False)
res = {}
for fs, groups in FEATSETS.items():
    for cn, mk in CLF.items():
        m = mk().fit(X(refs, groups), yr); p = m.predict(X(qry, groups))
        n = int(sum(a == b for a, b in zip(p, yq)))
        res[f'{fs}|{cn}'] = dict(correct=n, all_correct=n == len(qry), per_item={r['qid']: dict(gt=r['cls'], pred=pp) for r, pp in zip(qry, p)})
out['reference_only_baselines'] = {k: dict(correct=v['correct'], of=len(qry), all_correct=v['all_correct']) for k, v in res.items()}
best = max(res, key=lambda k: res[k]['correct'])
out['best_reference_only'] = dict(name=best, correct=res[best]['correct'], of=len(qry), per_item=res[best]['per_item'],
                                  confusions=collections.Counter(f"{v['gt']}->{v['pred']}" for v in res[best]['per_item'].values() if v['gt'] != v['pred']).most_common())
# pooled leave-one-print-out audits (all 98 crops; all crops of the held-out print removed from training)
def lopo(target, groups, clf='logreg'):
    keys = sorted(set(r['key'] for r in recs)); ok = 0; tot = 0
    for k in keys:
        tr = [r for r in recs if r['key'] != k]; te = [r for r in recs if r['key'] == k]
        m = CLF[clf]().fit(X(tr, groups), [r[target] for r in tr]); p = m.predict(X(te, groups))
        ok += sum(a == r[target] for a, r in zip(p, te)); tot += len(te)
    return round(ok / tot, 3)
out['pooled_lopo_class_accuracy'] = {fs: {c: lopo('cls', g, c) for c in ('logreg', '1nn')} for fs, g in FEATSETS.items()}
out['pooled_lopo_class_chance'] = round(max(collections.Counter(r['cls'] for r in recs).values()) / len(recs), 3)
out['pooled_lopo_museum_accuracy'] = {fs: lopo('museum', g) for fs, g in FEATSETS.items()}
out['museum_majority_rate'] = round(max(collections.Counter(r['museum'] for r in recs).values()) / len(recs), 3)
# per-class trivial statistics
st = collections.defaultdict(list)
for r in recs: st[r['cls']].append((r['f']['mean'][0], r['f']['std'][0], r['f']['dark'][0], r['f']['linedens'][0], r['f']['grad'][0]))
out['per_class_trivial_stats_mean_sd'] = {c: {n: [round(float(np.mean([v[i] for v in vs])), 3), round(float(np.std([v[i] for v in vs])), 3)]
                                              for i, n in enumerate(['mean_tone', 'tone_std', 'dark_fraction', 'skeleton_density', 'gradient_mean'])} for c, vs in st.items()}
out['query_museum_by_class'] = {c: dict(collections.Counter(r['museum'] for r in qry if r['cls'] == c)) for c in sorted(set(yq))}
out['reference_museum_by_class'] = {c: dict(collections.Counter(r['museum'] for r in refs if r['cls'] == c)) for c in sorted(set(yq))}
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('best', best, res[best]['correct'], '/', len(qry))
for k, v in sorted(out['reference_only_baselines'].items(), key=lambda kv: -kv[1]['correct'])[:12]: print(k, v['correct'])
print('pooled class', out['pooled_lopo_class_accuracy'], 'chance', out['pooled_lopo_class_chance'])
print('museum', out['pooled_lopo_museum_accuracy'], 'majority', out['museum_majority_rate'])
