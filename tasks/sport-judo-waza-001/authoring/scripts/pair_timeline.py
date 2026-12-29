#!/usr/bin/env python3
"""Per compilation: time clusters of OCR-detected athlete names, with contest pairing and the contest's score events.

Usage: python -I pair_timeline.py <video_id> <id_competition> <judobase_dir> <ocr_dir>
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candidates import clusters, COMMON  # noqa: E402
from match_ocr import lev  # noqa: E402

TYPES = {"1": "IPP", "2": "WAI", "3": "WAZ", "4": "YUK"}


def main():
    vid, cid, jdir, odir = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    comp = json.load(open(jdir / f"comp_{cid}.json"))
    ocr = json.load(open(odir / f"{vid}.json"))
    persons, contests_of = {}, defaultdict(list)
    for c in comp["contests"]:
        for col in ("white", "blue"):
            persons[c[f"id_person_{col}"]] = (c[f"family_name_{col}"] or "", c[f"country_short_{col}"])
            contests_of[c[f"id_person_{col}"]].append(c)
    tok = defaultdict(set)
    for pid, (fam, _) in persons.items():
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
    cl = [(c[0], c[-1], len(c), pid) for pid, ts in seen.items() for c in clusters(ts)]
    cl.sort()
    for t0, t1, n, pid in cl:
        if n < 2:
            continue
        fam, cty = persons[pid]
        line = f"{t0:6.1f}-{t1:6.1f} n={n:2d} {fam} {cty}:"
        evs = []
        for c in contests_of[pid]:
            opp = c["id_person_blue"] if c["id_person_white"] == pid else c["id_person_white"]
            opp_seen = any(abs(t - t0) < 25 or abs(t - t1) < 25 for t in seen.get(opp, []))
            for e in c.get("events") or []:
                ty = TYPES.get(e["id_contest_event_type"])
                if not ty:
                    continue
                actor = (e.get("actors") or [{}])[0].get("id_person")
                if actor != pid and not opp_seen:
                    continue
                tags = ",".join(t["name"] for t in e["tags"])
                who = "S" if actor == pid else "O"
                evs.append(f"[{'*' if opp_seen else ' '}{c['round_name'][:5]} {who}{ty} {tags}]")
        print(line, " ".join(evs)[:400])


if __name__ == "__main__":
    main()
