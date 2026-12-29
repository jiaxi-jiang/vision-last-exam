#!/usr/bin/env python3
"""Prior baselines for sport-sumo-kimarite-001 (no video used).

Usage: python -I baselines.py <gt.json> <bout_manifest.json> <jsa_rows.json>[,<jsa_rows2.json>...] <out.json>

Reference corpus: every official result row of the source tournament(s) (JSA archive; makuuchi, juryo
and makushita), minus the bouts used in the task. Rows whose kimarite is outside the task's allowed list
are dropped (a solver must answer from the list).
  A  constant: answer the corpus' most common allowed kimarite for every bout.
  B  class prior, sampled: answer each bout by sampling the corpus distribution over allowed kimarite;
     expected per-bout accuracy and P(all correct) are computed exactly.
  B* class prior, best constant per bout = A (the argmax of B).
  C  uniform guess over the allowed list: per-bout 1/K, all correct K^-N.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

JP2CODE = {"寄り切り": "yorikiri", "寄り倒し": "yoritaoshi", "押し出し": "oshidashi", "押し倒し": "oshitaoshi",
           "突き出し": "tsukidashi", "突き倒し": "tsukitaoshi", "送り出し": "okuridashi", "叩き込み": "hatakikomi",
           "引き落とし": "hikiotoshi", "突き落とし": "tsukiotoshi", "肩透かし": "katasukashi", "上手投げ": "uwatenage",
           "下手投げ": "shitatenage", "小手投げ": "kotenage", "掬い投げ": "sukuinage", "上手出し投げ": "uwatedashinage",
           "下手出し投げ": "shitatedashinage", "首投げ": "kubinage", "極め出し": "kimedashi", "送り倒し": "okuritaoshi"}
MERGE = {"hatakikomi": "hatakikomi_or_hikiotoshi", "hikiotoshi": "hatakikomi_or_hikiotoshi"}


def main():
    G = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    man = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    rows = []
    for f in sys.argv[3].split(","):
        rows += json.loads(Path(f).read_text(encoding="utf-8"))
    truth, allowed = G["bouts"], list(G["allowed_codes"])
    used = {(b["basho_id"], b["kakuzuke"], b["day"], b["east"], b["west"]) for b in man["bouts"]}
    corpus = Counter()
    dropped = Counter()
    for r in rows:
        if r["playoff"] or not r["winner"]:
            continue
        key = (r["basho_id"], r["kakuzuke"], r["day"], r["east"]["shikona"], r["west"]["shikona"])
        if key in used:
            continue
        c = JP2CODE.get(r["kimarite"])
        c = MERGE.get(c, c)  # hatakikomi and hikiotoshi scored as one class
        if c in allowed:
            corpus[c] += 1
        else:
            dropped[r["kimarite"]] += 1
    n = sum(corpus.values())
    p = {c: corpus[c] / n for c in allowed}
    mode = max(allowed, key=lambda c: p[c])
    gtc = Counter(truth.values())
    N, K = len(truth), len(allowed)
    a_ok = sum(1 for v in truth.values() if v == mode)
    b_exp = sum(p[v] for v in truth.values())
    b_all = math.exp(sum(math.log(p[v]) if p[v] > 0 else -math.inf for v in truth.values()))
    res = dict(
        n_bouts=N, n_allowed=K, corpus_rows=n, corpus_dropped_outside_list=dict(dropped.most_common()),
        corpus_distribution={c: round(p[c], 4) for c in sorted(allowed, key=lambda c: -p[c])},
        gt_distribution=dict(gtc.most_common()),
        A_constant_mode=dict(answer=mode, bouts_correct=a_ok, all_correct=int(a_ok == N)),
        B_class_prior_sampled=dict(expected_bouts_correct=round(b_exp, 3), p_all_correct=b_all),
        C_uniform=dict(expected_bouts_correct=round(N / K, 3), p_all_correct=K ** -N),
    )
    Path(sys.argv[4]).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
