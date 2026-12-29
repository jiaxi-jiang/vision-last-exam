"""Within-class museum separability (NGA vs CMA) for classes holding both museums, LBP and all simple features, leave-one-print-out;
and a museum-matching adversary: predict each query's class from references of the query's own museum only (oracle museum)."""
import os
import json, sys, collections, warnings
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings('ignore')
import importlib.util
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
T = sys.argv[1].rstrip('/') + '/'
spec = importlib.util.spec_from_file_location('bl', os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/' + 'scripts/baselines_lib.py'); bl = importlib.util.module_from_spec(spec); spec.loader.exec_module(bl)
recs = bl.load(T)
out = {}
for groups, name in ((['lbp'], 'lbp'), (bl.GROUPS, 'all')):
    per = {}
    for c in sorted(set(r['cls'] for r in recs)):
        rs = [r for r in recs if r['cls'] == c]
        if len(set(r['museum'] for r in rs)) < 2: continue
        keys = sorted(set(r['key'] for r in rs)); ok = tot = 0
        for k in keys:
            tr = [r for r in rs if r['key'] != k]; te = [r for r in rs if r['key'] == k]
            if len(set(r['museum'] for r in tr)) < 2: continue
            m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)).fit(bl.X(tr, groups), [r['museum'] for r in tr])
            ok += sum(p == r['museum'] for p, r in zip(m.predict(bl.X(te, groups)), te)); tot += len(te)
        maj = max(collections.Counter(r['museum'] for r in rs).values()) / len(rs)
        per[c] = dict(acc=round(ok / tot, 3), n=tot, majority=round(maj, 3))
    out['within_class_museum_lopo_' + name] = per
# museum-restricted reference matching (adversary knows each query's museum and uses only same-museum references)
refs = [r for r in recs if r['role'] == 'reference']; qry = [r for r in recs if r['role'] == 'query']
ok = 0
for q in qry:
    pool = [r for r in refs if r['museum'] == q['museum']]
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)).fit(bl.X(pool, bl.GROUPS), [r['cls'] for r in pool])
    ok += m.predict(bl.X([q], bl.GROUPS))[0] == q['cls']
out['same_museum_reference_logreg_correct'] = int(ok); out['n_queries'] = len(qry)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(json.dumps(out, indent=1))
