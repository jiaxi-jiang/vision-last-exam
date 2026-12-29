#!/usr/bin/env python3
"""Split each compilation into ippon segments (blur-transition runs) and attach OCR-detected athletes and the
official judobase contest/score candidates.

Usage: python -I segments.py <video_map.json> <shots_dir> <ocr_dir> <judobase_dir> <out.json>
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candidates import COMMON  # noqa: E402
from match_ocr import lev  # noqa: E402

TYPES = {"1": "ippon", "2": "waza-ari-awasete-ippon", "3": "waza-ari", "4": "yuko"}
NAGE = {"29", "30", "31", "33", "35"}


def blur_boundaries(rows, fps):
    b, run = [], []
    for i, lap, df, hd in rows:
        if lap < 40:
            run.append(i)
        else:
            if len(run) >= 6:
                b.append(((run[0]) / fps, (run[-1] + 1) / fps))
            run = []
    return b


def main():
    vmap = json.load(open(sys.argv[1]))
    sdir, odir, jdir = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    allseg = []
    for vid, cid in vmap.items():
        sh = json.load(open(sdir / f"{vid}.json"))
        fps, rows = sh["fps"], sh["rows"]
        dur = len(rows) / fps
        bnds = blur_boundaries(rows, fps)
        edges = [0.0] + [x for bb in bnds for x in bb] + [dur]
        segs = [(edges[k], edges[k + 1]) for k in range(0, len(edges), 2)]
        comp = json.load(open(jdir / f"comp_{cid}.json"))
        persons, contests = {}, comp["contests"]
        for c in contests:
            for col in ("white", "blue"):
                persons[c[f"id_person_{col}"]] = c[f"family_name_{col}"] or ""
        tok = defaultdict(set)
        for pid, fam in persons.items():
            for w in re.split(r"[\s\-]+", fam.upper()):
                if len(w) >= 4:
                    tok[w].add(pid)
        ocr = json.load(open(odir / f"{vid}.json"))
        hits_t = []
        for t, text in ocr["frames"]:
            hs = set()
            for w in set(re.findall(r"[A-Z]{4,}", text.upper())) - COMMON:
                h = set(tok.get(w, ()))
                if not h and len(w) >= 6:
                    for k, ps in tok.items():
                        if len(k) >= 6 and lev(w, k) <= 1:
                            h |= ps
                hs |= h
            hits_t.append((t, hs))
        for k, (a, b) in enumerate(segs):
            if b - a < 4:
                continue
            cnt = defaultdict(int)
            for t, hs in hits_t:
                if a <= t < b:
                    for h in hs:
                        cnt[h] += 1
            seen = {p for p, n in cnt.items() if n >= 1}
            pairs = [c for c in contests if c["id_person_white"] in seen and c["id_person_blue"] in seen]
            cands = []
            for c in (pairs or [c for c in contests if (c["id_person_white"] in seen or c["id_person_blue"] in seen)]):
                for e in c.get("events") or []:
                    ty = TYPES.get(e["id_contest_event_type"])
                    if ty not in ("ippon", "waza-ari-awasete-ippon"):
                        continue
                    actor = (e.get("actors") or [{}])[0].get("id_person")
                    if not pairs and actor not in seen:
                        continue
                    tags = [t for t in e["tags"]]
                    cancel = sorted({t["name"] for e2 in c["events"] for t in e2["tags"] if t["id_group"] == "123"})
                    cands.append(dict(contest=c["contest_code_long"], weight=c["weight"], round=c["round_name"],
                                      scorer=persons.get(actor), scorer_id=actor,
                                      scorer_colour="white" if actor == c["id_person_white"] else "blue",
                                      white=c["person_white"], blue=c["person_blue"],
                                      cw=c["country_short_white"], cb=c["country_short_blue"],
                                      type=ty, tech=[t["name"] for t in tags if t["id_group"] in NAGE],
                                      other=[t["name"] for t in tags if t["id_group"] not in NAGE],
                                      cancel=cancel, time_sc=e["time_sc"], is_gs=e["is_gs"], id_event=e["id_event"],
                                      paired=bool(pairs)))
            allseg.append(dict(video=vid, id_competition=cid, seg=k, t0=round(a, 2), t1=round(b, 2),
                               names={persons[p]: n for p, n in sorted(cnt.items(), key=lambda x: -x[1])},
                               cands=cands))
    json.dump(allseg, open(sys.argv[5], "w"), indent=1)
    for s in allseg:
        cs = "; ".join(f"{'P' if c['paired'] else '?'} {c['scorer']}({c['scorer_colour'][0]}) {c['weight']} {c['type'][:5]} "
                       f"{'/'.join(c['tech']) or '-'} {','.join(c['other'])}{' CANCEL' if c['cancel'] else ''}"
                       for c in s["cands"])
        nm = ",".join(f"{k}:{v}" for k, v in list(s["names"].items())[:4])
        print(f"{s['video'][:5]} s{s['seg']:02d} {s['t0']:6.1f}-{s['t1']:6.1f} [{nm}] => {cs[:300]}")


if __name__ == "__main__":
    main()
