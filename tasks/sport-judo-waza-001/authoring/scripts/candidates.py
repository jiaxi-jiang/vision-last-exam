#!/usr/bin/env python3
"""Build candidate (compilation segment -> official judobase throw score) list from OCR matches.

Usage: python -I candidates.py <map.json> <judobase_dir> <throw_scores.json> <ocr_dir> <out.json>
map.json: {"<video_id>": "<id_competition>", ...}
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from match_ocr import lev  # noqa: E402

COMMON = {"ROUND", "FINAL", "WOMEN", "BRONZE", "IPPON", "TOKYO", "GROUP", "JUDO", "WORLD", "MASTERS", "TIMES"}


def clusters(ts, gap=12.0):
    out = []
    for t in sorted(ts):
        if out and t - out[-1][-1] <= gap:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def main():
    vmap = json.load(open(sys.argv[1]))
    jdir, scores, odir = Path(sys.argv[2]), json.load(open(sys.argv[3]))["rows"], Path(sys.argv[4])
    allc = []
    for vid, cid in vmap.items():
        comp = json.load(open(jdir / f"comp_{cid}.json"))
        ocr = json.load(open(odir / f"{vid}.json"))
        persons = {}
        for c in comp["contests"]:
            for col in ("white", "blue"):
                persons[c[f"id_person_{col}"]] = c[f"family_name_{col}"] or ""
        tok = defaultdict(set)
        for pid, fam in persons.items():
            for w in re.split(r"[\s\-]+", fam.upper()):
                if len(w) >= 4:
                    tok[w].add(pid)
        seen = defaultdict(list)
        for t, text in ocr["frames"]:
            for w in set(re.findall(r"[A-Z]{4,}", text.upper())) - COMMON:
                hits = set(tok.get(w, ()))
                if not hits and len(w) >= 6:
                    for k, ps in tok.items():
                        if len(k) >= 6 and lev(w, k) <= 1:
                            hits |= ps
                for h in hits:
                    seen[h].append(t)
        evs = [r for r in scores if r["id_competition"] == cid and r["score_type"] in ("ippon", "waza-ari-awasete-ippon")]
        opp_id = {}
        for c in comp["contests"]:
            opp_id[(c["contest_code_long"], c["id_person_white"])] = c["id_person_blue"]
            opp_id[(c["contest_code_long"], c["id_person_blue"])] = c["id_person_white"]
        n_by_scorer = defaultdict(int)
        for r in evs:
            n_by_scorer[r["scorer_id"]] += 1
        for r in evs:
            s = r["scorer_id"]
            o = opp_id.get((r["contest_code"], s))
            sc = clusters(seen.get(s, []))
            oc = clusters(seen.get(o, []))
            for c1 in sc:
                both = [c2 for c2 in oc if c2[0] - 10 <= c1[-1] and c1[0] - 10 <= c2[-1]]
                if both or (n_by_scorer[s] == 1 and len(c1) >= 2):
                    span = c1 + [t for c2 in both for t in c2]
                    allc.append(dict(video=vid, id_competition=cid, competition=r["competition"], t0=min(span),
                                     t1=max(span), n_scorer=len(c1), n_opp=sum(len(c2) for c2 in both),
                                     evidence="scorer+opponent" if both else "scorer-only(single ippon)",
                                     **{k: r[k] for k in ("contest_code", "weight", "round", "scorer", "scorer_country",
                                                          "opponent", "score_type", "technique", "other_tags",
                                                          "time_sc", "is_gs", "contest_cancel_tags", "id_event",
                                                          "scorer_colour")}))
    allc.sort(key=lambda x: (x["video"], x["t0"]))
    json.dump(allc, open(sys.argv[5], "w"), indent=1)
    for c in allc:
        print(f"{c['video']} {c['t0']:6.1f}-{c['t1']:6.1f} {c['weight']:>5} {c['scorer'][:22]:22s} vs {c['opponent'][:22]:22s}"
              f" {c['score_type'][:5]} {c['technique'][0]:20s} {','.join(c['other_tags'])[:22]:22s} {c['evidence'][:8]}"
              f"{' CANCEL' if c['contest_cancel_tags'] else ''}")
    print(len(allc))


if __name__ == "__main__":
    main()
