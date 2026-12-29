#!/usr/bin/env python3
"""Assemble the task's GT, oracle, clip spec and manifest from the review log.

Usage: python -I assemble_task.py <review_log.jsonl> <map files comma-separated> <jsa rows comma-separated>
                                  <videos.txt> <task_dir> <seed>

Accepted reviews carry: id (YouTube ID), sub (bout index inside a multi-bout video, optional),
kimarite (JSA Japanese name), clip t0/t1 (seconds in the downloaded video), winner_side (left/right).
Bouts are shuffled with the seed and numbered b01..bNN.
"""
import json
import random
import sys
from pathlib import Path

JP2CODE = {"寄り切り": "yorikiri", "寄り倒し": "yoritaoshi", "押し出し": "oshidashi", "押し倒し": "oshitaoshi",
           "送り出し": "okuridashi", "叩き込み": "hatakikomi", "引き落とし": "hikiotoshi", "突き落とし": "tsukiotoshi",
           "上手投げ": "uwatenage", "下手投げ": "shitatenage", "小手投げ": "kotenage", "掬い投げ": "sukuinage",
           "上手出し投げ": "uwatedashinage", "下手出し投げ": "shitatedashinage", "肩透かし": "katasukashi"}
LOGO_MASK_1080P = [1536, 14, 76, 76]


def main():
    log = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    maps = {}
    for f in sys.argv[2].split(","):
        for o in json.load(open(f, encoding="utf-8")):
            if "bouts" in o:  # makushita five-bout compilation
                for i, b in enumerate(o["bouts"], 1):
                    maps[(o["id"], i)] = dict(b, day=o["day"], kakuzuke=3, multi=True, dur=o["dur"])
            elif o.get("status") == "ok":
                maps[(o["id"], 0)] = o
    rows = []
    for f in sys.argv[3].split(","):
        rows += json.load(open(f, encoding="utf-8"))
    titles = {}
    for l in open(sys.argv[4], encoding="utf-8"):
        p = l.rstrip("\n").split("|")
        titles[p[0]] = "|".join(p[1:-1])
    task = Path(sys.argv[5])
    seed = int(sys.argv[6])
    acc = [r for r in log if r.get("decision") == "accept"]
    random.Random(seed).shuffle(acc)
    bouts, spec, gt, winners = [], [], {}, {}
    for i, r in enumerate(acc, 1):
        bid = f"b{i:02d}"
        m = maps[(r["id"], r.get("sub", 0))]
        assert m["kimarite"] == r["kimarite"], (r, m)
        code = JP2CODE[r["kimarite"]]
        # find the JSA row for basho id / names
        jr = [x for x in rows if x["day"] == m["day"] and not x["playoff"] and
              {x["east"]["shikona"], x["west"]["shikona"]} == {m["east"], m["west"]}]
        assert len(jr) == 1, (r, len(jr))
        jr = jr[0]
        win = jr[jr["winner"]]["shikona"]
        side = r["winner_side"]
        gt[bid] = code
        winners[bid] = dict(side="L" if side == "left" else "R", mawashi=r["winner_mawashi"])
        spec.append(dict(bid=bid, video_id=r["id"], t0=r["t0"], t1=r["t1"]))
        bouts.append(dict(bid=bid, file=f"clips/{bid}.mp4", gt=code, kimarite_jp=r["kimarite"],
                          technic_id=jr["technic_id"], basho_id=jr["basho_id"], kakuzuke=jr["kakuzuke"], day=jr["day"],
                          east=jr["east"]["shikona"], west=jr["west"]["shikona"], winner=win,
                          winner_rank=jr[jr["winner"]]["rank"], winner_side_in_first_frame=side, winner_mawashi=r["winner_mawashi"],
                          video=dict(id=r["id"], url=f"https://www.youtube.com/watch?v={r['id']}", title=titles.get(r["id"]),
                                     bout_index_in_video=r.get("sub") or None),
                          clip_window_sec=[r["t0"], r["t1"]], clip_duration_sec=round(r["t1"] - r["t0"], 2),
                          tachiai_sec=r.get("tachiai"), decided_sec=r.get("decided"), review_note=r.get("note")))
    # closed list = the classes that occur in the GT (no unverified distractor classes)
    allowed = [c for c in JP2CODE.values() if c in set(gt.values())]
    (task / "tests").mkdir(parents=True, exist_ok=True)
    (task / "tests/gt.json").write_text(json.dumps(dict(task="vle/sport-sumo-kimarite-001", allowed_codes=allowed,
                                                         bouts=gt), indent=1) + "\n", encoding="utf-8")
    (task / "authoring").mkdir(parents=True, exist_ok=True)
    (task / "authoring/clip_spec.json").write_text(json.dumps(dict(masks_1080p=[LOGO_MASK_1080P], bouts=spec), indent=1) + "\n")
    (task / "authoring/winners.json").write_text(json.dumps(winners, indent=1) + "\n")
    (task / "authoring/selection_manifest.json").write_text(json.dumps(dict(task="vle/sport-sumo-kimarite-001",
        n_bouts=len(bouts), allowed_codes=allowed, logo_mask_1080p=LOGO_MASK_1080P, bouts=bouts), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    sol = task / "solution/solve.sh"
    sol.parent.mkdir(parents=True, exist_ok=True)
    sol.write_text("#!/usr/bin/env bash\n# Reference oracle: writes the Japan Sumo Association's officially recorded kimarite of each bout.\n"
                   "set -euo pipefail\nworkspace=\"${VLE_WORKSPACE_DIR:-/workspace}\"\nmkdir -p \"$workspace\"\n"
                   "cat <<'JSON' > \"$workspace/answer.json\"\n" + json.dumps(gt, separators=(",", ":")) + "\nJSON\n")
    from collections import Counter
    print(len(bouts), Counter(gt.values()).most_common())
    print("winners", "".join(winners[k]["side"] for k in sorted(winners)))
    print("total clip sec", round(sum(r["t1"] - r["t0"] for r in acc), 2), "allowed", allowed)


if __name__ == "__main__":
    main()
