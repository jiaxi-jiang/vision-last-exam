#!/usr/bin/env python3
"""Write authoring/selection_manifest.json: per-clip source, FineGym label and screening notes, plus the
candidates that were reviewed and dropped.
Usage: python -I make_manifest.py <segments.json> <task_dir>
"""
import json
import sys
from pathlib import Path

seg_p, task = Path(sys.argv[1]), Path(sys.argv[2])
spec = json.loads((task / "authoring/clip_spec.json").read_text())
voc = {e["code"]: e for e in json.loads((task / "environment/assets/vocabulary.json").read_text())}
segs = {(s["vid"], s["event_key"], s["seg_key"]): s for s in json.loads(seg_p.read_text())}
SETNAME = {1: "vault", 23: "FX side salto", 24: "FX front salto", 25: "FX back salto", 33: "BB flight salto",
           34: "BB flight handspring", 35: "BB dismount", 41: "UB circle", 42: "UB flight same bar", 44: "UB dismount"}
TW = "exact twist/turn count taken from FineGym (not independently counted)"
NOTES = {
 "V1b": "Yurchenko entry (round-off onto board, back handspring onto table) and one stretched back salto seen; untwisted landing facing the table; federation logo masked; ends at f124 before a judges' monitor enters", 
 "V2": "Yurchenko entry and one stretched twisting back salto seen; landing facing the table (integer twist count); " + TW,
 "V3": "Yurchenko entry and one stretched twisting back salto seen; landing with back to the table (half-integer count); " + TW,
 "V5": "Yurchenko entry and one stretched twisting back salto seen; landing facing the table (integer count); " + TW,
 "V6": "starts at f12 (camera cut at f11 from a face close-up); Yurchenko entry, one stretched twisting back salto, landing with back to the table (half-integer count); " + TW,
 "V7": "Yurchenko half-on entry (round-off, back handspring with 1/2 turn onto table) and one stretched front salto seen; landing facing the table; beam-side monitor shows a picture, not a name; " + TW,
 "V9": "Tsukahara entry (round-off/half turn onto table) and one stretched twisting back salto; landing facing the table; " + TW,
 "V10": "Tsukahara entry and one stretched twisting back salto; landing facing the table; " + TW,
 "V11": "front handspring entry and one stretched twisting front salto; landing facing the table; two runway name monitors covered with keyframed boxes during the whip pan and a tracked box afterwards (checked frame by frame); " + TW,
 "V12": "starts at f5 (cut at f4); Yurchenko half-on entry and one stretched twisting front salto; landing facing the table; " + TW,
 "V13": "front handspring entry, one piked front salto with a half turn, landing facing the table; logo bug masked; ends at f104 before a name lower-third",
 "F1b": "one stretched twisting back salto; ends at f42 because a round-off follows the landing; logo bug masked; " + TW,
 "F2": "one stretched twisting back salto, landing facing back along the pass (integer count); " + TW,
 "F3": "one stretched twisting back salto; ends at f50, before the punch front that follows (half-integer landing, facing forward); " + TW,
 "F3b": "one stretched twisting back salto, landing facing forward (half-integer count); arena display motion-blurred and illegible; 30 fps source; " + TW,
 "F4": "one stretched twisting back salto, landing facing back (integer count); " + TW,
 "F5c": "two back saltos in tuck, no twist seen; 30 fps source",
 "F7b": "two back saltos in a straight (stretched) body, no twist seen",
 "F8": "two back saltos in tuck with twisting in the first salto, landing facing back (integer count); " + TW,
 "F9": "two back saltos in tuck with twisting, landing facing back (integer count); arena name display covered by a tracked box; " + TW,
 "F10": "one stretched front salto with twist; ends at f43 (landing f39-41, a round-off starts at f44); " + TW,
 "F12": "arabian entry (half turn into a forward double salto) in tuck; two saltos",
 "B1": "beam dismount: two back saltos in tuck, no twist",
 "B2": "beam dismount: two back saltos in pike, no twist; arena name displays covered by tracked boxes",
 "B3": "beam dismount: one stretched twisting back salto; arena name displays covered by tracked boxes; " + TW,
 "B4": "beam dismount: one stretched twisting back salto; logo bug masked; ends at f66 before a name lower-third (from about f72); " + TW,
 "B5": "beam dismount: one stretched twisting back salto; arena name displays covered by tracked boxes; " + TW,
 "B6": "back layout on the beam landing one foot after the other (step-out), no twist",
 "B7": "back layout on the beam landing on both feet together, no twist; federation logo masked",
 "B8": "free aerial cartwheel (no hand support) landing across the beam; ends at f39 before a second aerial element starts at f40",
 "B10": "front salto tucked landing across the beam; tracked boxes over the arena name display slightly overlap the beam, take-off feet (f20-f28) and landing (f38-f43) remain visible",
 "B11": "front salto piked landing across the beam; tracked boxes over the arena name display slightly overlap the beam, take-off and landing remain visible",
 "U1b": "dismount from high bar: two back saltos in tuck with a twist; ends at f90 (close-up cut at f102); " + TW,
 "U2b": "dismount: two back saltos in a stretched body, no twist; logo bug masked; arena ranking board illegible",
 "U3": "dismount: two back saltos in pike, no twist; jumbotron shows the live feed only",
 "U4": "dismount: two forward saltos in tuck from a back swing",
 "U5": "dismount: two back saltos in pike, no twist",
 "U7": "pike sole circle backward on the bar finishing with a half turn to handstand",
 "U8": "giant circle backward finishing with a full turn to handstand; still camera; " + TW,
 "U10": "counter (Tkachev-type) release over the high bar in straddle, regrasp",
 "U11": "counter (Tkachev-type) release over the high bar in pike, regrasp",
 "U12": "forward salto release (Jaeger-type) in straddle, regrasp on the high bar; logo bug masked; arena ranking board illegible",
 "U13": "forward salto release (Jaeger-type) in pike, regrasp on the high bar",
}
DROPPED = {
 "V1": "coach occludes the table at the support phase", "V4": "judges' monitor shows the gymnast's bib and name before and after the vault",
 "V8": "on-screen vault graphic, camera loses the gymnast", "F1": "name lower-third over the element", "F5": "camera misses the take-off",
 "F6": "crouched landing makes the shape/count doubtful", "F7": "replaced by a clearer instance (F7b)", "F11": "ambiguous window (two candidate elements)",
 "F13": "in-scene name board legible", "B9": "possible hand touch on the beam", "B12": "camera cut mid-salto", "U1": "too far from camera (U1b used)",
 "U2": "replaced by a clearer instance (U2b)", "U6": "circle element could not be verified from the video", "U9": "circle element could not be verified from the video",
}
assert set(NOTES) == {c["tag"] for c in spec}
clips = []
for c in spec:
    s = segs[(c["video_id"], c["event_key"], c["seg_key"])]
    clips.append(dict(clip=c["clip"], code=c["code"], element=voc[c["code"]]["element"], apparatus=c["apparatus"],
                      finegym=dict(gym288_clabel=c["clabel"], name=c["finegym_name"], set=SETNAME[s["set"]], split=s["split"],
                                   event_key=c["event_key"], segment_key=c["seg_key"],
                                   element_abs_sec=[s["abs_t0"], s["abs_t1"]]),
                      source=dict(video_id=c["video_id"], channel=s["channel"], title=s["title"], upload_date=s["upload_date"],
                                  source_height=s["height"], fps=c["fps"]),
                      clip_abs_sec=[c["clip_abs_t0"], c["clip_abs_t1"]], n_frames=c["frame_b"] - c["frame_a"] + 1,
                      static_masks_xywh=c["static_masks"], tracked_boxes=len(c["tracked_boxes"]), keyframed_boxes=len(c["keyframed_boxes"]),
                      screening=NOTES[c["tag"]], review_tag=c["tag"]))
out = dict(task="vle/sport-gymnastics-elements-001", n_clips=len(clips), clips=clips,
           dropped_candidates=DROPPED,
           dropped_note="V1, V8, F1, F5 and F11 were dropped from candidate sheets; the other ten after review of provisional clips",
           note="clip_abs_sec is the time in the full YouTube video; the clip shows frames [clip_abs_sec[0], clip_abs_sec[1]).")
(task / "authoring/selection_manifest.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(len(clips), "clips")
