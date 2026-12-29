#!/usr/bin/env python3
"""Resolve each planned throw to its official judobase event row and write work/plan/meta.json.
Ambiguous compilation segments (same scorer in several contests) are resolved by the
judogi colour of the thrower in the footage plus the opponent identity read off the footage
(RESOLVE below)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
plan = json.loads((ROOT / "work/plan/plan_v1.json").read_text())
cw = json.loads((ROOT / "work/cand_windows.json").read_text())
segs = {(s["video"], s["seg"]): s for s in json.loads((ROOT / "work/segments.json").read_text())}
rows = {r["id_event"]: r for r in json.loads((ROOT / "work/throw_scores.json").read_text())["rows"]}
vm = json.loads((ROOT / "work/video_map.json").read_text())
RESOLVE = {  # id -> contest code, with the evidence used
    "A01": ("gs_uae2026_0001_m_0066_0004", "blue opponent's back patch reads CHERNOV UKR; scoreboard BRN vs UKR, Round of 32"),
    "T01": ("gs_jpn2026_0001_m_p100_0008", "SAITO throws in the white judogi (back patch T. SAITO JPN), his only white-judogi throw score at the event; blue opponent's back patch reads KGZ"),
    "D08": ("masters_2026_0001_m_0060_0067", "DAVLATOV throws in white; scoreboard KAZ vs JPN, FINAL, FUKUDA Yamato"),
    "D14": ("masters_2026_0001_m_p100_0035", "TUROBOYEV (blue) final vs KIM Minjong KOR; counter to an o-soto attack"),
    "L02": ("gs_sui2026_0002_f_0052_0020", "name banner BLANDINE PONT at the start of the live shot"),
    "B14": ("wc_sen2026_0001_m_0081_0039", "other RAJABLI score in the segment is an osaekomi"),
    "T07": ("gs_jpn2026_0001_m_0081_0017", "other TCKAEV score in the segment is an osaekomi"),
    "Q08": ("gp_chn2026_0002_f_0063_0019", "single throw score of this scorer in the segment; scoreboard FAZLIU KOS vs YILDIZ TUR, "
                                           "ROUND OF 16, clock 0:48 (= 192 s)"),
}
meta = {}
for tid, val in plan.items():
    if tid.startswith("_"):
        continue
    label, colour, live, reps = val
    v = cw[tid]["v"]
    s = segs[(v, cw[tid]["seg"])]
    cands = s["cands"]
    if tid in RESOLVE:
        c = [x for x in cands if x["contest"] == RESOLVE[tid][0]]
        note = RESOLVE[tid][1]
    else:
        c = [x for x in cands if x.get("paired")] or cands
        c = [x for x in c if x["tech"]]
        note = "single throw score of this scorer in the segment"
    assert len(c) == 1, (tid, [x["contest"] for x in c])
    c = c[0]
    r = rows[c["id_event"]]
    norm = lambda t: t[0] + t[1:].lower()
    assert [norm(t) for t in r["technique"]] == [label] and r["scorer_colour"] == colour, (tid, r["technique"], label, r["scorer_colour"], colour)
    meta[tid] = dict(label=label, colour=colour, video=v, id_competition=r["id_competition"], competition=r["competition"],
                     date=r["date"], contest_code=r["contest_code"], id_fight=r["id_fight"], id_event=r["id_event"],
                     weight=r["weight"], round=r["round"], white=r["white"], blue=r["blue"], country_white=r["country_white"],
                     country_blue=r["country_blue"], scorer=r["scorer"], score_type=r["score_type"], side=[t for t in r["other_tags"] if t in ("Left", "Right")],
                     other_tags=r["other_tags"], time_sc=r["time_sc"], is_gs=r["is_gs"], official=r["official"],
                     cancel_tags=r["contest_cancel_tags"], resolution=note)
(ROOT / "work/plan/meta.json").write_text(json.dumps(meta, indent=1))
print(len(meta))
for k, m in meta.items():
    print(k, m["label"], m["colour"], m["contest_code"], m["round"], m["white"], m["country_white"], "|", m["blue"], m["country_blue"], m["score_type"], m["side"], m["cancel_tags"])
