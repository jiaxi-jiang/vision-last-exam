#!/usr/bin/env python3
"""Write authoring/selection_manifest.json and authoring/clip_spec.json for sport-judo-waza-001, and copy the
per-clip box logs under the neutral clip names.

Usage: make_manifest.py <spec.json> <clip_map.json> <meta.json> <sources.json> <screening.json> <log_dir> <task_dir>
"""
import json
import shutil
import sys
from pathlib import Path

spec_p, map_p, meta_p, src_p, scr_p, log_dir, task = (Path(a) for a in sys.argv[1:8])
spec = {c["id"]: c for c in json.loads(spec_p.read_text())}
cmap = json.loads(map_p.read_text())
meta = json.loads(meta_p.read_text())
src = json.loads(src_p.read_text())
scr = json.loads(scr_p.read_text())
vocab = {e["code"]: e for e in json.loads((task / "environment/assets/vocabulary.json").read_text())}
auth = task / "authoring"
(auth / "evidence/boxlog").mkdir(parents=True, exist_ok=True)

clips = []
for cid, tid in cmap.items():
    c, m = spec[tid], meta[tid]
    v = src[c["video"]]
    log = json.loads((log_dir / f"{tid}_boxes.json").read_text())
    shutil.copyfile(log_dir / f"{tid}_boxes.json", auth / "evidence/boxlog" / f"{cid}_boxes.json")
    code = c["label"].lower()
    clips.append(dict(
        clip=cid, code=code, technique=vocab[code]["name"], group=vocab[code]["group"],
        scorer_colour=c["colour"], author_id=tid,
        judobase=dict(
            id_competition=m["id_competition"], competition=m["competition"], date=m["date"],
            contest_code=m["contest_code"], id_fight=m["id_fight"], id_event=m["id_event"],
            url=f"https://judobase.ijf.org/#/competition/contest/{m['contest_code']}",
            api=("https://data.ijf.org/api/get_json?params[action]=contest.find&params[id_competition]="
                 f"{m['id_competition']}&params[id_weight]=0&params[order_by]=cnum&params[limit]=0"
                 "&params[part]=info,score_list,events"),
            category=("M " if "_m_" in m["contest_code"] else "W ") + m["weight"] + " kg", round=m["round"],
            white=f"{m['white']} ({m['country_white']})", blue=f"{m['blue']} ({m['country_blue']})",
            scorer=m["scorer"], score_type=m["score_type"], technique_tag=m["label"], side_tags=m["side"],
            contest_time_s=m["time_sc"], golden_score=m["is_gs"] == "1", official=m["official"] == "1",
            cancel_tags=m["cancel_tags"]),
        resolution=m.get("resolution", ""),
        source=dict(video_id=c["video"], channel=v["channel"], channel_id=v["channel_id"], title=v["title"],
                    event=v["description"].splitlines()[0], upload_date=v["upload_date"],
                    url=v["webpage_url"], source_height=v["height"], fps=v["fps"]),
        shots=[dict(kind=s["kind"], src_sec=[s["a"], s["b"]],
                    manual_masks=[k for k in ("static", "keyed", "tracked") if s.get(k)]) for s in c["segments"]],
        n_frames=len(log),
        frames_with_masks=sum(1 for f in log if f["boxes"]),
        screening=scr[tid],
    ))
manifest = dict(task="vle/sport-judo-waza-001", n_clips=len(clips), clips=clips)
(auth / "selection_manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
full = dict(clip_map=cmap, black_frames_between_shots=4, scale="1280x720 area", pad_px=12, crf=27,
            spec=[spec[t] for t in cmap.values()])
(auth / "clip_spec.json").write_text(json.dumps(full, indent=1) + "\n")
print(len(clips), "clips;", sum(c["n_frames"] for c in clips), "frames")
