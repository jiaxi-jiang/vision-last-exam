# Provenance and authoring notes: `sport-gymnastics-elements-001`

## Task

The solver gets 43 silent, graphics-masked clips of elite women's artistic gymnastics, cut from the live camera feed of competition broadcasts. Each clip ends with one target element. The solver must name it with one code from a closed 182-code vocabulary.

- The clips are 11 vaults, 11 bars, 10 beam and 11 floor.
- The vocabulary is every FineGym `gym288` class in ten element groups. It is given as `vocabulary.json`.
- Reward is 1 only if all 43 codes are exactly right.
- The decisive skills are:
  - counting twists inside a salto (1.5/2/2.5/3 on floor, 2/2.5/3 on beam dismounts, 0–2.5 on vault);
  - counting saltos (single vs double);
  - body shape (tuck vs pike vs stretched, straddle vs pike on bars releases);
  - vault entry family (Yurchenko, Yurchenko half-on, Tsukahara, front handspring);
  - landing details (step-out vs legs together on beam);
  - entry tricks (arabian, from back swing or front swing).

## Sources

All 16 videos are full-session competition streams published by official channels on YouTube under the standard licence. `NOTICE` lists the channel, title and upload date of each.

| Channel | Videos | Clips |
|---|---|---|
| World Gymnastics Channel (FIG) | 2017 World Championships: AA final and both apparatus-final days | 12 |
| USA Gymnastics | 2017 World Cups (Melbourne, Baku, London, Paris, Cottbus) | 12 |
| Спортивная гимнастика России | Russian Championships 2017, 2018 and 2019, Russian Cup 2018 | 13 |
| British Gymnastics | British Championships 2016 and 2017 | 6 |

- **All sources are 1080p.** 13 videos are native 25 fps and 3 are native 30 fps.
- **Download.** `scripts/download_section.sh` used `yt-dlp --download-sections` to fetch only short sections, video-only (so audio was never fetched), with no cookies and no account.
  - All downloads were treated as untrusted: each went into its own directory, Python ran with `-I`, and nothing downloaded was executed.
  - `selection_manifest.json` gives every clip's absolute time range in its source video.
- **Rejected sources.** FineGym also labels five 60 fps uploads (2012 and 2016 US Olympic Trials, 2018 Cottbus World Cup). They were reviewed and not used:
  - they are third-party re-uploads, not official channels;
  - the Cottbus upload is 720p with frame blending (a 50i-to-60p conversion), and on a twisting element it was less clear than a native 1080p25 official feed;
  - the Trials feeds show athlete names on LED ribbons.
- **Labels.** FineGym v1.1 (`finegym_annotation_info_v1.1.json`, `gym288_{train,val}_element*.txt`, `gym288_categories.txt`), CC BY-NC 4.0, from the project page.

## Ground truth

- **Definition.** Each clip's answer is FineGym's `gym288` label of the target element, mapped to the task code.
  - The 182 codes are the `gym288` classes of FineGym sets 1 (vault), 23/24/25 (floor salto families), 33/34/35 (beam flight elements and dismounts) and 41/42/44 (bars circles, same-bar flights and dismounts), renumbered per apparatus in FineGym class order (`scripts/make_spec.py`).
  - Leaps, jumps and turns (sets 21/22/31/32) and bars transition flights (set 43) were left out of the vocabulary and the clips.
- **Who labelled.** FineGym's labels come from trained annotators. They used decision trees that follow the FIG Code of Points, and the labels were cross-validated (Shao et al., CVPR 2020, Sec. 3). The labels are not official judging-panel calls.
- **Target rule.** A clip window runs from shortly before the target element to shortly after its landing. It is cut so that no other element starts after the target (`scripts/prov_clips.py`, hand-trimmed windows in `make_spec.py`).
  - Vault windows start 1.2 s before FineGym's second stage (the support phase), so the run-up and board entry are visible.
- **Screening (`selection_manifest.json`, field `screening`).** Candidates were first picked from FineGym segments on contact sheets. 53 were then built as provisional clips and reviewed frame by frame on full-frame sheets and gymnast-centred crops. A candidate was kept only if these could all be seen and agreed with the label:
  - entry (vault family, arabian, swing direction);
  - salto direction and salto count;
  - body shape;
  - landing orientation parity: a half-integer twist count lands facing the other way;
  - the beam landing (one foot after the other vs feet together).
- **Dropped.** 15 candidates were dropped: 10 at the provisional-clip stage and 5 earlier, from the candidate sheets (`dropped_candidates`). Six classes were refilled with another instance. The reasons were:
  - a coach occluding the table;
  - camera loss or a camera cut mid-salto;
  - a crouched landing that made the shape doubtful;
  - a possible hand touch on the beam;
  - an ambiguous window;
  - bars circle elements I could not verify;
  - name boards or graphics that could not be cut out;
  - a clearer instance of the same class being available.
- **Twist counts** follow the FineGym labels; landing parity was checked against every label.

## Clip construction

1. **Provisional clips.** Each 1080p section was cut to the review window with `ffmpeg -ss` and scaled to 1280×720 (CRF 20), at native fps (`work/prov/`). All windows, masks and boxes are in frames of these clips.
2. **Trims.** Windows were cut hand-by-hand to one continuous camera shot, and so that the target is the last element. Examples:
   - V6 starts after a cut from a face close-up;
   - B8 ends before a second aerial element;
   - F1b, F3 and F10 end before the next element of the tumbling pass;
   - V13 and B4 end before a name lower-third appears;
   - V1b ends before a judges' monitor enters.
   - `scripts/cuts.py` (HSV-histogram and difference jumps) finds **0 cuts in all 43 final clips** (`evidence/cuts_final.json`).
3. **Masks** (`build_clips.py`, logs in `evidence/boxlog/`):
   - **Static black boxes** cover broadcaster logo bugs in 7 clips: British Gymnastics 2017 streams, and the federation logo in the Russian 2019 streams.
   - **Tracked black boxes** cover in-arena screens that print the gymnast's bib, nation and name, in 7 clips: the Longines displays at the 2017 Worlds, and two runway monitors at the 2018 Russian Championships. Each box is placed on a reference frame and carried through every frame by a similarity transform estimated from the scene around it (`track_boxes.py`: Shi-Tomasi features, pyramidal Lucas-Kanade, RANSAC), with 10 px padding.
   - **Keyframed boxes.** For the fast whip pan in c34, where flow tracking failed, boxes were keyframed every 3 frames from a gridded frame sequence and linearly interpolated.
   - The clips carry **no broadcast graphics at all** inside their windows: no score boxes, D/E scores, names, captions or clocks. Windows were chosen to avoid them, not just masked.
4. **Encoding.** Each clip goes through these steps:
   - masked frames are piped as raw video to libx264 (CRF 27, preset slow, yuv420p) at native fps, with `-an -sn -dn`;
   - SEI NAL units removed (`filter_units=remove_types=6`);
   - `-map_metadata -1`, `-map_chapters -1`, bitexact flags, `+faststart`;
   - written as neutral names `clips/c01..c43.mp4`, in an order shuffled with seed 20261228.
   - The result is 43 files, 3,295 frames, 129.9 s, 20.26 MiB including `vocabulary.json`.
   - Rebuild with `python -I build_clips.py clip_spec.json <prov_dir> <out_dir> <log_dir> 27`. A rebuild from the provisional clips reproduced all 43 files byte for byte (2026-12-28).

## Leak checks (evidence in `evidence/`)

- **Audio:** none. The sections were video-only and `-an` was applied. `prescreen_media.py` reports 0 audio streams for all 43 files.
- **Metadata:** no source ID, title or URL in any file. The only container tags are the generic brand tags, `handler_name=VideoHandler` and `encoder=Lavc libx264`, and `strings` shows nothing else readable.
- **Overlays, visual.**
  - Full-frame sheets at every 3rd frame were reviewed for the 7 tracked-box clips, and every 6th frame for the other 36, confirming that the boxes follow the displays through pans and zooms.
  - `element_sheets/cNN.jpg` tiles every 2nd frame of every final clip.
- **Overlays, automated, every frame.** `static_overlay_check.py` decodes all 3,295 frames at 480×270. Over every 1 s window it flags textured pixels that stay fixed to the frame while the camera moves, which is the signature of a broadcast graphic. Results are in `static_overlay_check.json`, with strips in `static_overlay_strips/`; three large strips were converted from PNG to JPEG after the run.
  - 13 clips have a blob of 60 px or more. All were inspected. They are in-scene structures that stay put during short holds or small pans: floor and mat edges, beam and bar cables, arena banners, an arena ranking board, a white wall, and the mask edges.
  - c11 and c13 are whole-frame flags from an almost still camera.
  - None is a graphic.
- **Remaining scene information** was reviewed and kept, because none of it names the gymnast or the element:
  - event banners in the arenas ("КУБОК РОССИИ", "ПЕРВЕНСТВО РОССИИ", World Cup branding);
  - arena ranking boards, illegible at this size;
  - jumbotrons showing the live picture;
  - bib numbers on the gymnasts;
  - motion-blurred arena displays (c07).
  - Gymnasts appear as in the public broadcast; no names, scores or captions are in frame.

## Composition

| Apparatus | Clips | Contents |
|---|---|---|
| Vault | 11 | 5 Yurchenko (0, 1, 1.5, 2, 2.5 twists), 2 Yurchenko half-on (½ and 1½ off), 2 Tsukahara (1 and 2 twists), 2 front handspring (piked front ½, stretched front 1½) |
| Floor | 11 | 5 single back layouts with 1.5 / 2 / 2.5 / 2.5 / 3 twists; double back tuck, double back layout, full-in tuck, double-double tuck; front layout full; arabian double tuck |
| Beam | 10 | dismounts: double back tuck, double back pike, layout with 2 / 2.5 / 3 twists; on the beam: back layout step-out vs legs together, aerial cartwheel, front tuck vs front pike |
| Bars | 11 | circles: pike sole circle with ½ turn, giant with 1/1 turn; releases: Tkachev straddle vs pike, Jaeger straddle vs pike; dismounts: double back tuck with full twist, double back pike, double layout, double layout with full twist, double front tuck |

- There are 42 distinct codes. FX26 (back layout 2.5 twists) occurs twice.
- The clips come from 16 videos and four channel groups, so many different gymnasts appear. No gymnast-to-code lookup is possible from the task.

## Baselines (`baselines.json`, `scripts/baselines.py`)

The corpus is the 24,684 FineGym `gym288` train+val instances of the 182 vocabulary classes, minus the 43 selected segments. No baseline looks at the video. The apparatus is treated as known, since any frame shows it.

| Method | Clips exact (/43) | All 43 |
|---|---|---|
| U: uniform over 182 codes | 0.24 expected | 10⁻⁹⁷ |
| UA: uniform within the clip's apparatus | 0.98 expected | 10⁻⁷¹ |
| SA: sample from the apparatus's corpus prior | 2.2 expected | 10⁻⁶³ |
| M0: global majority code | 0 | 0 |
| MA: majority code of the apparatus | 1 | 0 |
| MS: diagnostic, **true FineGym set** given, set majority | 6 | 0 |
| MT: diagnostic, **everything but the twist count** given, majority twist count | 26 | 0 |

Notes:
- The GT code's rank within its apparatus prior ranges from 1 to 29, with a median of 8.
- MT shows how much of the task is twist counting. With the entry, direction, salto count and shape all given, the prior still gets 17 of 43 wrong. 32 of the 43 clips belong to an element skeleton that has several twist-count variants.
- No pretrained model is available in the solver image.
- **Frontier runs** (xhigh, offline): GPT-6.3 42/43 and Opus 5.6 40/43, both reward 0.

## Solvability Reason

Each element's code is fixed by motion that the clip shows in full: the run-up, take-off and entry, the whole flight and the landing, in one continuous shot at 1280×720 and native 25/30 fps.

- **Apparatus** is obvious from any frame.
- **Vault family** follows from the entry:
  - round-off onto the board and back handspring onto the table (Yurchenko), with or without a half turn before the table (half-on);
  - round-off or half turn onto the table (Tsukahara);
  - forward run into a front handspring.
- **Salto direction and count** follow from the rotation of the head-hip axis.
- **Shape** follows from the knee and hip angles at the middle of the salto.
- **Twist count** follows from tracking the body's long-axis rotation through the flight. At 25 fps a layout salto of about 0.9–1.0 s airtime gives about 22–25 frames, which is about 7–10 frames per twist even for a triple. The twist count must also agree with the landing direction: a half-integer count lands facing the other way.
- **Bars releases.** Straddle vs pike is the leg configuration over the bar. Tkachev (counter, backward over the bar) vs Jaeger (forward salto) is the direction of the flight.
- **Beam step-out** is one foot landing after the other, against both feet at once.

The answer is unique because:
- each clip's target is the last element in the window, and the window is one shot that shows it completely;
- candidates whose label could not be supported by what the clip shows were dropped;
- the instruction explains how to read the vocabulary (twist vs turn wording, body shapes, vault entries, step-out, arabian, release names), and gives the frame rate of each clip.

## Checks run (2026-12-28)

- `validate_tasks.py`: PASSED, 0 errors and 0 warnings, both standalone and with the task inside a `tasks/` checkout of the VLE repo.
- `prescreen_media.py`: OK. 43 videos, 20.26 MiB, 1280×720, 25 fps (30 fps for c07, c10, c23), 0 audio streams. Prompt audit OK.
- `audit_prompt_examples.py`: 0 matching examples, 0 periodic series. The only JSON example in the instruction uses placeholders.
- Oracle (`solution/solve.sh` and `gt.json`) scores 1. No answer file scores 0. Both exit 0.
- `scripts/test_malformed.py`: all 52 malformed or adversarial answers give reward 0 with exit 0. They include:
  - array, integer, null, empty or object values; lowercase, padded or unpadded codes; element names instead of codes;
  - unknown codes (VT41, FX00, HB01); NaN/Infinity/float tokens; UTF-16; oversize, symlink or directory answers; deep nesting;
  - missing or extra clips; duplicate, whitespace-colliding, uppercase or unpadded keys; the gt.json structure itself;
  - wrong apparatus prefix; per-apparatus majority; two clips swapped;
  - near misses: a 2 twist called 2.5 or 1.5, 3 called 2.5, double tuck called pike, double pike called tuck, double layout called pike, Yurchenko layout given a full twist, Yurchenko 1.5 called 2, handspring entry called Yurchenko half-on entry, and the pairs Tkachev straddle/pike, front tuck/pike and step-out/legs together swapped.
- `cuts.py` on the final clips: 0 cuts. `static_overlay_check.py`: no graphics (see above).

## Frontier check notes (author, 2026-12-29)

- GPT-6.3 Astra xhigh run 1 (Codex CLI 0.180.0, airgapped): reward 0, 42/43 clips. The only error is `c23`: GT `VT16` (Yurchenko, stretched salto backward, no twist), answered `VT12` (same with 1 turn).
- Re-inspection of `c23` (evidence `c23_postflight_*.jpg`: delivered frames 62–83 and the 1080p source over the same span):
  - The camera views the post-flight diagonally, so a pure salto keeps the same body side towards the camera and swaps front and back between upright and inverted.
  - At the upright point of the post-flight (source frames 3–4), the front of the leotard faces the camera.
  - At the inverted point (frames 11–15), the back faces the camera. The competitor number on the lower back is visible in frames 13–15.
  - Over that half-salto, a full twist would put the body about half-way through its twist, so the front would face the camera while inverted. It does not, so the FineGym label (no twist) is supported and the model's extra turn is a visual error.
- Claude Opus 5.6 xhigh run 1 (Claude Code 2.1.332, built-in web tools disabled, no MCP, airgapped): reward 0, 40/43 clips, 1328 s. All three errors are on bars and reverse the salto direction:
  - `c28` Jaeger straddle (`UB35`, forward salto to the high bar) answered as Tkachev straddle (`UB32`, counter over the high bar);
  - `c35` Jaeger piked (`UB36`) answered as Tkachev piked (`UB33`);
  - `c08` double salto forward tucked dismount (`UB45`) answered as double salto backward tucked (`UB44`).
- GPT-6.3 Astra got all three right, and Opus got `c23` right. The two models share no error.
