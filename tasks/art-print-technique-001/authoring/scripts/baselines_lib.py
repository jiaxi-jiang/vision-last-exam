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
GROUPS = ['mean', 'std', 'hist', 'grad', 'orient', 'fft', 'dark', 'linedens', 'lbp']
def X(rs, groups): return np.array([sum((r['f'][g] for g in groups), []) for r in rs])
def load(T):
    man = json.load(open(T + 'authoring/selection_manifest.json'))['items']
    return [dict(file=it['file'], cls=it['cls'], role=it['role'], museum=it['museum'], key=it['museum'] + ':' + it['accession'], qid=it.get('query_id'),
                 f=feats(T + 'environment/assets/' + it['file'])) for it in man]
