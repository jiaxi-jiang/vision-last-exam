#!/usr/bin/env python3
"""Prior baselines for sport-gymnastics-elements-001, from FineGym v1.1 gym288 element frequencies.

Usage: python -I baselines.py <finegym_ann_dir> <clip_spec.json> <tests/gt.json> <out.json>

Corpus: every gym288 train+val element instance whose class is in the task vocabulary (FineGym sets
1, 23, 24, 25, 33, 34, 35, 41, 42, 44), minus the 43 selected segments (leave-them-out).
None of the baselines looks at the video. Apparatus is treated as known (it is obvious from any frame);
"set" is the finer FineGym set (e.g. beam flight element vs beam dismount, floor forward vs backward
salto family), given to the strongest prior as a diagnostic.
  U   uniform over the 182 codes (expected values)
  UA  uniform over the codes of the clip's apparatus (expected values)
  SA  sample from the corpus prior of the clip's apparatus (expected values)
  M0  single most frequent code overall, for every clip
  MA  most frequent code of the clip's apparatus
  MS  most frequent code of the clip's true FineGym set (diagnostic oracle on set)
  MT  everything except the twist/turn count is given (true element name with "with <n> twist|turn"
      removed); predict the most frequent twist count for that skeleton (diagnostic: how much of the
      task is twist counting)
Scores: clips correct out of 43, per apparatus, all-correct (expected probability for random baselines).
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ann, spec_p, gt_p, out_p = map(Path, sys.argv[1:5])
SETS = {1: "VT", 23: "FX", 24: "FX", 25: "FX", 33: "BB", 34: "BB", 35: "BB", 41: "UB", 42: "UB", 44: "UB"}
rows = []
for l in (ann / "gym288_categories.txt").read_text().splitlines():
    m = re.match(r"Clabel:\s*(\d+);\s*set:\s*(\d+);\s*Glabel:\s*\d+;\s*\(\w+\)\s*(.*)", l.strip())
    if m and int(m.group(2)) in SETS:
        rows.append((int(m.group(1)), int(m.group(2)), re.sub(r"\s+", " ", m.group(3).strip())))
c2code, c2set, cnt, skel = {}, {}, Counter(), {}
for cl, st, name in sorted(rows):
    p = SETS[st]; cnt[p] += 1
    c2code[cl] = f"{p}{cnt[p]:02d}"; c2set[cl] = st
    skel[c2code[cl]] = (p, re.sub(r"\s*with [\d.]+ (twist|turn)", "", name))
code2set = {c2code[c]: c2set[c] for c in c2code}
spec = json.loads(spec_p.read_text())
gt = json.loads(gt_p.read_text())["clips"]
assert all(gt[s["clip"]] == s["code"] == c2code[s["clabel"]] for s in spec)
held = {f"{s['video_id']}_{s['event_key']}_{s['seg_key']}" for s in spec}

corpus, n_held = Counter(), 0
for fn in ("gym288_train_element_v1.1.txt", "gym288_val_element.txt"):
    for l in (ann / fn).read_text().split("\n"):
        if not l.strip():
            continue
        key, cl = l.split()
        cl = int(cl)
        if cl not in c2code:
            continue
        if key in held:
            n_held += 1
            continue
        corpus[c2code[cl]] += 1
assert n_held == len(spec), n_held

by_app = defaultdict(Counter); by_set = defaultdict(Counter); by_skel = defaultdict(Counter)
for c, n in corpus.items():
    by_app[c[:2]][c] += n; by_set[code2set[c]][c] += n; by_skel[skel[c]][c] += n
n_app = {p: cnt[p] for p in cnt}


def det_score(pred):
    ok = {k for k in gt if pred[k] == gt[k]}
    per = {p: f"{sum(1 for k in ok if gt[k][:2] == p)}/{sum(1 for v in gt.values() if v[:2] == p)}" for p in n_app}
    return dict(clips_correct=len(ok), n_clips=len(gt), correct_by_apparatus=per, all_correct=int(len(ok) == len(gt)))


def exp_score(probs):
    return dict(expected_clips_correct=round(sum(probs.values()), 3), n_clips=len(gt),
                log10_p_all_correct=round(sum(math.log10(p) if p > 0 else -math.inf for p in probs.values()), 1))


mode = lambda c: c.most_common(1)[0][0]
scores = {
    "U_uniform_182": exp_score({k: 1 / 182 for k in gt}),
    "UA_uniform_given_apparatus": exp_score({k: 1 / n_app[v[:2]] for k, v in gt.items()}),
    "SA_sample_apparatus_prior": exp_score({k: by_app[v[:2]][v] / sum(by_app[v[:2]].values()) for k, v in gt.items()}),
    "M0_global_majority": det_score({k: mode(corpus) for k in gt}),
    "MA_majority_given_apparatus": det_score({k: mode(by_app[v[:2]]) for k, v in gt.items()}),
    "MS_majority_given_true_set": det_score({k: mode(by_set[code2set[v]]) for k, v in gt.items()}),
    "MT_majority_twist_given_true_skeleton": det_score({k: mode(by_skel[skel[v]]) if by_skel[skel[v]] else v for k, v in gt.items()}),
}
n_twist_family = sum(1 for v in gt.values() if len(by_skel[skel[v]]) > 1)
rank = {}
for k, v in gt.items():
    order = [c for c, _ in by_app[v[:2]].most_common()]
    rank[k] = order.index(v) + 1 if v in order else None
out = dict(corpus_instances=sum(corpus.values()), held_out_segments=n_held,
           corpus_by_apparatus={p: sum(c.values()) for p, c in by_app.items()},
           apparatus_modes={p: [mode(c), round(c[mode(c)] / sum(c.values()), 3)] for p, c in by_app.items()},
           gt_rank_within_apparatus_prior=rank,
           gt_corpus_frequency_within_apparatus={k: round(by_app[v[:2]][v] / sum(by_app[v[:2]].values()), 4) for k, v in gt.items()},
           clips_whose_skeleton_has_several_twist_counts=n_twist_family,
           scores=scores)
out_p.write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(scores, indent=1))
print("apparatus modes", out["apparatus_modes"], "corpus", out["corpus_instances"])
print("gt ranks", sorted(rank.values()), "twist-family clips", n_twist_family)
