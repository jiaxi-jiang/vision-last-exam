#!/usr/bin/env python3
"""Index official IJF judobase score events by throwing technique.

Usage: python -I index_judobase.py <judobase_dir> <out.json>
For every contest of every comp_<id>.json, every event whose tags contain a nage-waza technique tag
(tag groups 29 ashi-waza, 30 koshi-waza, 31 ma-sutemi-waza, 33 te-waza, 35 yoko-sutemi-waza) is listed with
score type, side tag, scorer, opponent, contest code, timing, and flags for anything that complicates the call
(cancel tags anywhere in the contest, events without tags, osaekomi tag on the event).
"""
import json
import sys
from pathlib import Path

NAGE_GROUPS = {"29": "ashi-waza", "30": "koshi-waza", "31": "ma-sutemi-waza", "33": "te-waza", "35": "yoko-sutemi-waza"}
SCORE_TYPES = {"1": "ippon", "2": "waza-ari-awasete-ippon", "3": "waza-ari", "4": "yuko", "8": "no-score"}


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows, vocab = [], {}
    for f in sorted(src.glob("comp_*.json")):
        d = json.loads(f.read_text())
        for c in d.get("contests") or []:
            evs = c.get("events") or []
            cancel_tags = sorted({t["name"] for e in evs for t in e["tags"] if t["id_group"] == "123"})
            for e in evs:
                techs = [t for t in e["tags"] if t["id_group"] in NAGE_GROUPS]
                for t in techs:
                    vocab.setdefault(t["name"], {"id_tag": t["id_tag"], "group": NAGE_GROUPS[t["id_group"]], "n": 0})
                    vocab[t["name"]]["n"] += 1
                if not techs:
                    continue
                actor = (e.get("actors") or [{}])[0]
                pid = actor.get("id_person")
                if pid == c["id_person_white"]:
                    colour, opp = "white", c["person_blue"]
                elif pid == c["id_person_blue"]:
                    colour, opp = "blue", c["person_white"]
                else:
                    colour, opp = None, None
                rows.append(dict(
                    id_competition=c["id_competition"], competition=c["competition_name"], date=c["date_raw"],
                    contest_code=c["contest_code_long"], id_fight=c["id_fight"], weight=c["weight"],
                    round=c["round_name"], mat=c["mat"],
                    scorer=f"{actor.get('family_name','')} {actor.get('given_name','')}".strip(),
                    scorer_country=actor.get("country_short"), scorer_id=pid, scorer_colour=colour, opponent=opp,
                    white=c["person_white"], blue=c["person_blue"], country_white=c["country_short_white"],
                    country_blue=c["country_short_blue"], winner=c["id_winner"],
                    score_type=SCORE_TYPES.get(e["id_contest_event_type"], e["id_contest_event_type"]),
                    technique=[t["name"] for t in techs], technique_tag_ids=[t["id_tag"] for t in techs],
                    other_tags=[t["name"] for t in e["tags"] if t["id_group"] not in NAGE_GROUPS],
                    group_name=sorted({t["group_name"] for t in e["tags"]}),
                    time_sc=e["time_sc"], time_sc_gs=e["time_sc_gs"], is_gs=e["is_gs"], time_real=e["time_real"],
                    official=e["official"], public=e["public"], id_event=e["id_event"],
                    contest_cancel_tags=cancel_tags, media=c.get("media"),
                ))
    out.write_text(json.dumps(dict(rows=rows, vocab=vocab), indent=1))
    print(len(rows), "technique events;", len(vocab), "technique tags")


if __name__ == "__main__":
    main()
