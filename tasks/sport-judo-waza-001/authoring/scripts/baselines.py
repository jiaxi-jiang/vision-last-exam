#!/usr/bin/env python3
"""Prior baselines for sport-judo-waza-001 (no video used).

Usage: baselines.py <task_dir> <throw_scores.json> <out.json>

* uniform: every clip answered uniformly at random from the 68 codes;
* majority-of-answer: every clip answered with the most frequent ground-truth technique (an
  oracle-informed upper bound for any constant answer);
* prior-argmax: every clip answered with the most frequent technique among the official IJF
  throw scores of 13 other 2025-2026 events (judobase; the ten 2026 events that supplied
  compilations are excluded);
* prior-sampling: every clip answered by sampling that prior (expected values).
Per-throw accuracy and the probability that all clips are correct (the task's reward) are given.
"""
import collections
import json
import math
import sys
from pathlib import Path

SOURCE_COMPS = {"3343", "3160", "3159", "3157", "3151", "3155", "3225", "3205", "3204", "3149"}


def main():
    task, scores, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    truth = json.loads((task / "tests" / "gt.json").read_text())["clips"]
    vocab = [v["code"] for v in json.loads((task / "environment" / "assets" / "vocabulary.json").read_text())]
    n = len(truth)
    cnt = collections.Counter()
    comps = set()
    for r in json.loads(scores.read_text())["rows"]:
        if r["id_competition"] in SOURCE_COMPS or r.get("official") != "1":
            continue
        for t in r["technique"]:
            if t.lower() in vocab:
                cnt[t.lower()] += 1
                comps.add(r["id_competition"])
    tot = sum(cnt.values())
    prior = {c: cnt[c] / tot for c in vocab}
    gt_counts = collections.Counter(truth.values())
    maj, maj_n = gt_counts.most_common(1)[0]
    parg = max(prior, key=prior.get)
    parg_n = gt_counts.get(parg, 0)
    exp_acc = sum(prior[v] for v in truth.values()) / n
    log_all = sum(math.log10(prior[v]) if prior[v] > 0 else float("-inf") for v in truth.values())
    res = dict(
        n_clips=n, n_codes=len(vocab),
        gt_class_counts=dict(sorted(gt_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        max_class_share=round(maj_n / n, 4),
        uniform=dict(per_throw_accuracy=round(1 / len(vocab), 4), p_all_correct=f"1e{n * math.log10(1 / len(vocab)):.1f}"),
        majority_of_answer=dict(code=maj, per_throw_accuracy=round(maj_n / n, 4), p_all_correct=0),
        prior_source=dict(events=sorted(comps), n_official_throw_scores=tot,
                          top10={c: round(prior[c], 4) for c in sorted(prior, key=prior.get, reverse=True)[:10]}),
        prior_argmax=dict(code=parg, per_throw_accuracy=round(parg_n / n, 4), p_all_correct=0),
        prior_sampling=dict(expected_per_throw_accuracy=round(exp_acc, 4),
                            p_all_correct=("0" if log_all == float("-inf") else f"1e{log_all:.1f}"),
                            gt_codes_with_zero_prior=sorted({v for v in truth.values() if prior[v] == 0})),
    )
    out.write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
