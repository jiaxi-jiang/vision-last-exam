#!/usr/bin/env python3
"""Add judobase rows for further planned throws to work/plan/meta.json (same fields and checks as
make_meta.py, which covers the throws in plan_v1). Ambiguous segments are resolved in RESOLVE.
Usage: make_meta_add.py <id> [<id> ...]   (ids must be in work/plan/plan_v2.json and work/cand_windows.json)"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
plan = json.loads((ROOT / "work/plan/plan_v2.json").read_text())
cw = json.loads((ROOT / "work/cand_windows.json").read_text())
segs = {(s["video"], s["seg"]): s for s in json.loads((ROOT / "work/segments.json").read_text())}
rows = {r["id_event"]: r for r in json.loads((ROOT / "work/throw_scores.json").read_text())["rows"]}
RESOLVE = {
    "A07": ("gs_uae2026_0001_m_0073_0060", "DOUKKALI throws in blue (back patch H. DOUKKALI MAR); scoreboard GEO vs MAR, "
                                           "MAR one waza-ari, clock 1:34 (= 146 s)"),
}
NOTES = {
    "Z02": "single throw score of this scorer in the segment; name banner LAURA BOGDAN, white back patch BOGDAN ROU",
    "A04": "single throw score of this scorer in the segment; name banner MINA GACIC, white opponent's back patch EASTON AUS",
}
meta_p = ROOT / "work/plan/meta.json"
meta = json.loads(meta_p.read_text())
for tid in sys.argv[1:]:
    label, colour, _ = plan[tid]
    s = segs[(cw[tid]["v"], cw[tid]["seg"])]
    if tid in RESOLVE:
        c = [x for x in s["cands"] if x["contest"] == RESOLVE[tid][0]]
        note = RESOLVE[tid][1]
    else:
        c = [x for x in s["cands"] if x["tech"] and not x["cancel"]]
        note = NOTES.get(tid, "single throw score of this scorer in the segment")
    assert len(c) == 1, (tid, [x["contest"] for x in c])
    r = rows[c[0]["id_event"]]
    norm = lambda t: t[0] + t[1:].lower()
    assert [norm(t) for t in r["technique"]] == [label] and r["scorer_colour"] == colour, (tid, r["technique"], r["scorer_colour"])
    assert not r["contest_cancel_tags"], (tid, r["contest_cancel_tags"])
    meta[tid] = dict(label=label, colour=colour, video=cw[tid]["v"], id_competition=r["id_competition"], competition=r["competition"],
                     date=r["date"], contest_code=r["contest_code"], id_fight=r["id_fight"], id_event=r["id_event"],
                     weight=r["weight"], round=r["round"], white=r["white"], blue=r["blue"], country_white=r["country_white"],
                     country_blue=r["country_blue"], scorer=r["scorer"], score_type=r["score_type"],
                     side=[t for t in r["other_tags"] if t in ("Left", "Right")], other_tags=r["other_tags"],
                     time_sc=r["time_sc"], is_gs=r["is_gs"], official=r["official"], cancel_tags=r["contest_cancel_tags"],
                     resolution=note)
    m = meta[tid]
    print(tid, m["label"], m["colour"], m["contest_code"], m["round"], m["white"], m["country_white"], "|", m["blue"],
          m["country_blue"], m["score_type"], m["side"], m["time_sc"])
meta_p.write_text(json.dumps(meta, indent=1))
print(len(meta))
