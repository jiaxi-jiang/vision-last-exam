#!/usr/bin/env python3
"""Match OCR'd compilation frames to athletes of the competition and list their throw-ippon scores.

Usage: python -I match_ocr.py <ocr.json> <comp_XXXX.json> <throw_scores.json> <out.json>
"""
import json
import re
import sys
from collections import defaultdict


def lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def main():
    ocr = json.load(open(sys.argv[1]))
    comp = json.load(open(sys.argv[2]))
    scores = json.load(open(sys.argv[3]))["rows"]
    persons = {}
    for c in comp["contests"]:
        for col in ("white", "blue"):
            pid = c[f"id_person_{col}"]
            persons[pid] = (c[f"family_name_{col}"] or "", c[f"given_name_{col}"] or "", c[f"country_short_{col}"])
    # token -> person ids (family-name tokens of length >= 4)
    tok = defaultdict(set)
    for pid, (fam, giv, cty) in persons.items():
        for w in re.split(r"[\s\-]+", fam.upper()):
            if len(w) >= 4:
                tok[w].add(pid)
    common = {"ROUND", "FINAL", "WOMEN", "BRONZE", "IPPON", "TOKYO", "GROUP", "JUDO", "WORLD", "MASTERS"}
    timeline = []
    for t, text in ocr["frames"]:
        words = set(re.findall(r"[A-Z]{4,}", text.upper())) - common
        hits = set()
        for w in words:
            if w in tok:
                hits |= tok[w]
            elif len(w) >= 6:
                for k, ps in tok.items():
                    if len(k) >= 6 and lev(w, k) <= 1:
                        hits |= ps
        if hits:
            timeline.append([t, sorted(hits)])
    # group: person -> list of times
    seen = defaultdict(list)
    for t, hs in timeline:
        for h in hs:
            seen[h].append(t)
    cid = comp["contests"][0]["id_competition"]
    by_scorer = defaultdict(list)
    for r in scores:
        if r["id_competition"] == cid and r["score_type"] in ("ippon", "waza-ari-awasete-ippon"):
            by_scorer[r["scorer_id"]].append(r)
    out = []
    for pid, ts in sorted(seen.items(), key=lambda x: x[1][0]):
        fam, giv, cty = persons[pid]
        out.append(dict(pid=pid, name=f"{fam} {giv}", country=cty, n_frames=len(ts), first=ts[0], last=ts[-1],
                        times=ts, throw_ippons=[dict(contest=r["contest_code"], opp=r["opponent"], round=r["round"],
                                                     weight=r["weight"], type=r["score_type"], tech=r["technique"],
                                                     side=r["other_tags"], cancel=r["contest_cancel_tags"],
                                                     t_sc=r["time_sc"]) for r in by_scorer.get(pid, [])]))
    json.dump(dict(timeline=timeline, persons=out), open(sys.argv[4], "w"), indent=1)
    for p in out:
        if p["n_frames"] >= 2:
            print(f"{p['first']:7.1f}-{p['last']:7.1f} n={p['n_frames']:3d} {p['name']} ({p['country']}) -> " +
                  "; ".join(f"{x['weight']} {x['round'][:6]} vs {x['opp']}: {x['type'][:5]} {x['tech']} {x['side']}"
                            f"{' CANCEL' + str(x['cancel']) if x['cancel'] else ''}" for x in p["throw_ippons"]))


if __name__ == "__main__":
    main()
