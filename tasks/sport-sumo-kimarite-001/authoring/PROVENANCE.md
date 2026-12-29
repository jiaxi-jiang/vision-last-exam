# Provenance and authoring notes: `sport-sumo-kimarite-001`

## Task

The solver gets 30 silent, logo-masked clips of single professional sumo bouts. For each clip it must name the winning technique (*kimarite*) that the Japan Sumo Association (JSA) officially recorded, choosing from a closed list of 9 codes. The official kimarite hatakikomi (slap-down) and hikiotoshi (pull-down) are scored as one class, `hatakikomi_or_hikiotoshi`; see "Revisions after frontier runs" at the end.

- The winner of every bout is given (side in the first frame plus mawashi colour), so only the technique is asked.
- Reward is 1 only if all 30 codes are exactly right.
- The decisive skill is decoding a fast, two-body contact action into a rule-defined vocabulary. The classes form deliberate minimal pairs:
  - belt grip vs open-hand push (`yorikiri`/`yoritaoshi` vs `oshidashi`/`oshitaoshi`);
  - forced out on his feet vs toppled by the attack (`-kiri`/`-dashi` vs `-taoshi`);
  - throwing arm over vs under the opponent's arm, or wrapped around it without the belt (`uwatenage` / `shitatenage` / `kotenage`);
  - pushed out from behind (`okuridashi`) vs from the front.

## Sources

- **Video.** 30 single-bout videos from the JSA's official YouTube channel **日本相撲協会公式チャンネル** (channel ID `UC6ZZhovRZpUA4VafgBdECZQ`, standard YouTube licence).
  - All are bouts of the November 2026 tournament (令和8年九州場所, Fukuoka), uploaded 2026-11-08 to 2026-11-22, the day of each bout.
  - IDs, titles and upload dates are in `NOTICE` and per bout in `selection_manifest.json` (`video.id`, `video.title`, `video.upload_date`).
  - Upload dates and channel IDs were re-fetched with `fetch_meta.sh` (metadata only, no download), and every title was checked against the manifest.
- **Footage.** The videos are the JSA's own house feed: 1920×1080, 29.97 fps progressive, shot from the front side (正面), so east is on the left at the tachiai.
  - There are no captions and no replays inside the bout.
  - The only graphic is the JSA logo in the top right corner.
  - The makushita five-bout compilations carry burned-in name captions and were not used.
- **Download.** `yt-dlp`, video-only H.264 stream, so audio was never fetched. No cookies, no account, sequential with pauses.
  - Each file went into its own new directory under `data_raw/`.
  - Python ran with `-I` and nothing downloaded was executed.
- **Ground truth.** The JSA's official bout records (決まり手 and winner) from `https://www.sumo.or.jp/ResultRikishiDataDaicho/torikumi/` (POST `basho_id=638`, every day, makuuchi and juryo; `fetch_jsa_results.sh`, `parse_jsa_results.py`).
  - Video titles ("東－西＜令和８年九州場所・N日目＞") were mapped to JSA rows by day and the two shikona (`map_videos.py`).
  - 188 single-bout videos mapped. 16 titles could not be parsed as a bout (interviews, compilations), and 1 had no matching JSA row.
- **Cross-check.** The JSA rows were cross-checked against the independent Sumo Reference database (sumodb, `crosscheck_sumodb.py`).
  - Kimarite and winner agree on 912 of 912 matched rows; 14 JSA rows had no sumodb match.
  - All 30 task bouts are among the 912 agreeing rows.

## Selection and review

1. **Candidates.**
   - From the mapped bouts, 84 candidates were listed, stratified by kimarite (`work/cands.txt`), and over-sampled for rare classes (throws, okuridashi, kotenage, tsukiotoshi).
   - The download queue was 108 videos; 4 were unavailable.
   - 77 bouts were reviewed in full.
2. **Locating the bout.**
   - `bout_finder.py` decodes every frame and finds the last long wide shot of the ring by the fraction of clay-coloured pixels. JSA transitions are zooms and pans, not hard cuts.
   - It renders a 0.5 s overview sheet of that shot.
3. **Frame-level review.**
   - For every candidate, `review_sheet.py` / `rv.sh` rendered an overview strip plus a dense strip of the decisive second at every 2nd–4th frame, cropped on the wrestlers. Some bouts also got an extra zoom sheet.
   - Each bout was watched frame by frame, and the decisive cue was written down with timestamps (`review_note` in the manifest).
   - The sheets for the 30 accepted bouts are in `evidence/bout_review/bNN_<video id>.jpg`. They are labelled in source-video seconds, and each clip's window is in `clip_spec.json`.
4. **Acceptance criteria.** A bout was kept only if all of these hold:
   - the official call's defining cue is visible in the live angle: grip and arm path, slap vs pull vs thrust, out on the feet vs toppled, behind vs in front;
   - the winner's back does not hide the action;
   - the gyoji (referee) does not occlude it;
   - the two mawashi colours are distinguishable;
   - no mono-ii, torinaoshi, fusensho, foul, or non-technique;
   - the kimarite is one of the common classes.
   - Any false start (matta) lies outside the clip window (e.g. b02's source has a matta about 22 s before the clip starts).
5. **Winner side.** `start_frames.py` rendered each clip's first frame and the frame 1 s later. The winner's side and mawashi colour were read from these sheets (`evidence/start_frames_b01-b10.jpg`, `b11-b20.jpg`, `b21-b30.jpg`). Four sides first marked "tbd" were resolved there.
6. **Outcome.** 30 accepted, 47 rejected.

| Rejection reason | n | Video IDs (JSA call) |
|---|---|---|
| Camera behind the winner; his back hides the grip, arm or hands | 13 | L7bX-QUpHqM (掬い投げ), WpGgFwvCWW8 (叩き込み), zku3QaA3OMg (寄り切り), Cn6TOaW4bds (寄り切り), eIAB_Slmz98 (下手出し投げ), vkJHB0_0g0I (上手投げ), TuVSRqKokns (引き落とし), tzL4ElpEcV4 (叩き込み), jCBun6MM-3Y (突き落とし), LMKtyWfjn8s (寄り切り), s3cDUV_iHk4 (寄り倒し), 2TtCtPI-z4A (押し倒し), eijWko_wK24 (押し出し) |
| Mawashi colours too similar to tell the arms apart | 7 | YGnHVp-h5tU (叩き込み), 54v5PqWvHTA (掬い投げ), rEOjaWaMItQ (下手投げ), d3f-3F4jc34 (下手投げ), jt4tNAXLnEs, V2X6WokuMUk, wLmsH_mxm9w (寄り切り, 上手投げ) |
| Occlusion at the decisive moment (gyoji or the other body) | 9 | b43GpHYN6CI (掬い投げ), q1EwypD8l_s (突き落とし), 1b3Y362-jck (突き落とし, gyoji), dY4AimfOl4g (下手投げ, gyoji), NEsA5Ht44Xc (突き落とし), ktX3dsemgoE, eKU3Q1IfADo, isB2tHNe-GY, 16gYzSXYeFk (寄り切り, 寄り倒し; gyoji, the winner's back or a camera pan) |
| Call not decidable from the footage | 14 | dqNDYaSioqQ (引き落とし: pull vs slap), 70ojoIXhI9s (寄り切り: push vs belt at the finish), Wu65SvsZycA (寄り切り), jxRHBXtmowU (押し出し), p5FHIpksPdQ (押し出し) (the last three: on his feet vs toppled not visible), a0JGhhFti0U (突き落とし: side thrust vs rear push), _LhWB73xCPc (押し倒し: slap-down vs push-down), E2Ch7kp99IQ (突き落とし: opponent's own momentum dive), i2n9r5H1VsQ, imTi56odrK0, R8w3OKSsRF8 (突き落とし: the decisive hand is hidden at a pivot, or a side thrust cannot be told from a pull), S6CX058tz_g, slgS8sfIv8U (寄り切り: push vs belt at the finish), yjYpGXARPmQ (上手投げ: hand on the belt vs on the upper back) |
| Decisive action only in a far wide shot, or bout too long for the 30 MiB budget | 2 | 96TMIalD4s4 (小手投げ), Fjf13s1I9wk (下手投げ) |
| Rare kimarite | 1 | Ri-4b81Hyzg (外掛け) |
| A clearer bout of the same class was available | 1 | nKWDstMInyY (送り出し) |

- **Classes with no usable bout.** All sukuinage, shitatedashinage and tsukiotoshi candidates failed review (review sheets of rejected bouts: `evidence/rejected_bouts/`). These classes were therefore left out of the closed list.
- **Code list.** All 9 codes occur in the GT.

## Composition

- 30 bouts: 21 makuuchi and 9 juryo, from 14 of the 15 days.
- Winners range from the yokozuna to juryo 12.
- Winner side in the first frame: 17 right, 13 left.

| Code | n | Clips |
|---|---|---|
| `hatakikomi_or_hikiotoshi` | 6 | b02, b13, b24, b25, b27, b30 (official: hatakikomi b13, b24, b30; hikiotoshi b02, b25, b27) |
| `oshidashi` | 5 | b01, b06, b08, b12, b15 |
| `uwatenage` | 4 | b03, b14, b20, b21 |
| `okuridashi` | 4 | b11, b18, b22, b29 |
| `yoritaoshi` | 3 | b17, b23, b26 |
| `yorikiri` | 3 | b04, b09, b28 |
| `oshitaoshi` | 2 | b07, b16 |
| `kotenage` | 2 | b10, b19 |
| `shitatenage` | 1 | b05 |

Clip order was shuffled (`assemble_task.py`, seed 20261122) and file names are neutral.

## Clip construction

1. **Window.**
   - The clip starts 0.5–0.6 s before the tachiai.
   - For the 8 long bouts (b04, b06, b09, b18, b21, b22, b26, b28) it instead starts 7.2–7.6 s before the decisive moment, mid-bout.
   - It ends 0.7–0.9 s after the decisive moment.
   - Clips are 2.1–9.8 s long, 185.8 s in total.
   - Everything later is cut: the winner's bow, the post-bout close-ups and the next bout.
  - A gunbai gesture in the last frames would only reveal the winner, which the instruction already gives.
2. **Mask.** The JSA logo at 1080p `[1548..1598, 26..75]` is covered by a black square: `[1536,14,76,76]` at 1080p, `[1024,9,51,51]` at 720p. The instruction states this mask.
3. **Encoding** (`build_clips.py`):
   - trim; `drawbox` mask; Lanczos scale to 1280×720; yuv420p;
   - libx264 (CRF 29, preset veryslow) at the native `30000/1001` fps, with `-an -sn -dn`;
   - SEI removed (`filter_units=remove_types=6`), `-map_metadata -1`, bitexact flags, faststart.
   - 30 files, 28.79 MiB (30,192,803 bytes).

## Leak checks (evidence in `evidence/`)

- **Audio.** None. The source stream was video-only and `-an` was applied. `prescreen_media.py` reports 0 audio streams for all 30 clips.
- **Metadata** (`metadata_check.txt`). The only container tags are the generic brand tags, `handler_name=VideoHandler`, `vendor_id` and `encoder=Lavc libx264`. A `strings` search for sumo/youtube/title/http/相撲/kimarite finds nothing.
- **Overlays, visual.** `overlay_check_b01-b10.jpg`, `b11-b20.jpg` and `b21-b30.jpg` tile every clip at 1 s steps, and every tile was reviewed. No caption, name, score or result graphic survives; the only non-scene element is the black logo square. The dense review sheets show every 2nd–4th frame of each decisive second, with no graphics either.
- **Overlays, automated, every frame** (`static_overlay_check.json`, `static_overlay_check.py`). Every frame of all 30 clips was decoded, and textured pixels that stay fixed in the frame over any 1 s window were flagged.
  - 25 clips stay below the 60 px review threshold (at most 56 px at 480×270).
  - Their bounding boxes are 1–3 px-wide frame-edge columns, thin bale lines, or (b16, 34 px) a patch of seated spectators, which was checked visually.
  - Five clips were flagged larger (b10, b13, b22, b25, b26). Their saved strips were inspected:
    - b13 and b25: the camera holds still on the crouched wrestlers before the tachiai, so the crowd reads as static;
    - b22: the camera holds nearly still during the clinch, so a patch of seated spectators reads as static;
    - b10 and b26: the textured straw bales during a slow pan.
  - None is a graphic.
- **Result timing.** No result caption exists in these videos. Every clip ends 0.7–0.9 s after the decisive moment, before any post-bout shot.
- **Remaining scene information.** The wrestlers are recognisable (public broadcast) and the tournament can be inferred. The tournament is from November 2026.

## Ground-truth conventions stated in the instruction

The definitions paraphrase the JSA's official kimarite descriptions (sumo.or.jp 決まり手八十二手). The instruction adds the conventions that the 30 official calls follow:

- **Merged class.** The instruction states plainly that the JSA records 叩き込み (hatakikomi) and 引き落とし (hikiotoshi) as two kimarite. They are scored as one class because the slap-vs-pull difference in the last instant often cannot be resolved on the broadcast camera.

- **`-kiri`/`-dashi` vs `-taoshi`.** It depends on whether the opponent is still on his feet when forced out, not on which body part touches first. This was checked frame by frame on the borderline cases (`evidence/taoshi_convention/`):
  - b01 and b15 (`oshidashi`): the loser walks back over the bales upright, after the pusher has let go, and only stumbles down the mound afterwards.
  - b23 (`yoritaoshi`): the winner, holding the belt, drives the loser off his feet. One foot brushes the slope outside the bales during the same drive, about 0.2 s before he lands on his back. A strict first-touch rule would call b23 `yorikiri`, so the instruction states the JSA's actual practice instead.
- **Throws.** A throw code applies even when the throw sends the opponent out.
- **Winner.** The winner is given, so the solver never has to decide who won.

## Solvability Reason

Each bout's code is determined by visible motion in the last one to two seconds, given the stated winner. The solver can follow a closed inference chain:

1. Identify the winner from the table (side in the first frame plus mawashi colour) and track both bodies to the end.
2. Classify the decisive contact:
   - hands on the mawashi with chests together;
   - open hands or extended arms on the chest, throat or armpit;
   - an arm wrapped around the opponent's arm;
   - a hand coming down on the back or neck;
   - a pull on the arm;
   - contact from behind.
3. Classify how the loser leaves:
   - walks or steps out upright;
   - toppled backwards at or over the edge;
   - brought down to the clay after the winner backs away or steps aside;
   - thrown over the winner's hip.
4. For throws, note on which side of the opponent's arm the throwing arm passes.

The (contact, exit) pair maps to exactly one of the 9 codes:

| Code | Visible cue |
|---|---|
| `yorikiri` | Belt grip, chest to chest. The loser goes out upright on his feet (b04, b09, b28). |
| `yoritaoshi` | Same grip. The loser is toppled at or over the edge onto his back or side (b17, b23, b26). |
| `oshidashi` | Open-hand or extended-arm push to the chest, throat or armpits, no belt grip. The loser steps out upright. |
| `oshitaoshi` | Same push. The loser is knocked backwards off his feet (b07, b16). |
| `okuridashi` | The winner is behind or beside the loser, who faces away when pushed out (b11, b18, b22, b29). |
| `hatakikomi_or_hikiotoshi` | The winner retreats or sidesteps and brings the forward-moving loser down to the clay, either with a hand coming down on the back, shoulder or neck, or by pulling the arm or shoulder toward himself. The loser lands face down or rolls onto his side or back. |
| `uwatenage` | The throwing arm passes over the opponent's arm, with the hand on his mawashi (often visible on the back of the belt; b03, b14, b20, b21). |
| `shitatenage` | The throwing arm passes under the opponent's arm, the opponent's arm lying over it (b05). |
| `kotenage` | The throwing arm wraps around the opponent's arm from outside, with the hand on the arm and not on the belt (b10, b19). |

Every accepted bout was kept only after its defining cue was seen on the frame-level sheets (`review_note` gives the frames). Ambiguous calls were removed, as listed in the rejection table. The answer is unique because the GT is the JSA's official record, confirmed independently by sumodb.

## Baselines (`baselines.json`, `scripts/baselines.py`)

The reference corpus is the other 726 makuuchi and juryo bouts of the same tournament whose kimarite is in the 9 scored classes (hatakikomi and hikiotoshi counted together).

| Method | Bouts correct (/30) | All 30 correct |
|---|---|---|
| A: constant mode (`yorikiri`) | 3 | 0 |
| B: sample from the corpus class prior | 4.10 expected | P = 5.9 × 10⁻³² |
| C: uniform over 9 codes | 3.33 expected | P = 9⁻³⁰ ≈ 2.4 × 10⁻²⁹ |

- **Classical CV heuristics.** No pretrained action model is available in the solver image. A heuristic that only detected "fall vs no fall" could at best separate `-taoshi`/throws/forward falls from step-outs. Within each group it would still have to pick among 3–5 codes per bout.
- **Frontier runs:** see "Frontier runs" below.

## Checks run (2026-12-29)

- `validate_tasks.py`: PASSED, 0 errors and 0 warnings, both standalone and inside a `tasks/` checkout.
- `prescreen_media.py`: OK.
  - Prompt audit OK (no-label-series, 0 example leak lines, 0 periodic series).
  - 30 videos, 28.79 MiB, 1280×720, 30000/1001 fps, 0 audio streams.
- `audit_prompt_examples.py`: 0 tasks with matching examples, 0 periodic series.
- `audit_asset_identity.py` (local throw-away commits): "one-sided". This is expected for a new task with no baseline version.
- Oracle (`solution/solve.sh`) scores 1. No answer file scores 0. Both exit 0.
- `scripts/test_malformed.py`: all 90 malformed or adversarial answers give reward 0 with exit 0. They include:
  - missing, empty, whitespace or invalid JSON; non-object roots; nested answers;
  - missing, extra, duplicate, whitespace-colliding, uppercase or unpadded keys;
  - non-string values; NaN and Infinity; uppercase, padded, hyphenated or Japanese codes; codes outside the list (`tsukiotoshi`, `tsukidashi`, `abisetaoshi`, `sukuinage`, `uwatedashinage`, `shitatedashinage`, `katasukashi`);
  - UTF-16, BOM, oversize, directory and symlink answers;
  - two bouts swapped;
  - every minimal-pair confusion applied to one bout and to all bouts of a class (`yorikiri`↔`oshidashi`, `yoritaoshi`→`yorikiri`, `oshitaoshi`→`oshidashi`, `yorikiri`→`yoritaoshi`, `kotenage`→`hatakikomi_or_hikiotoshi`, `uwatenage`↔`shitatenage`, `uwatenage`↔`kotenage`, `okuridashi`→`oshidashi`/`yorikiri`, …);
  - the official but unmerged codes `hatakikomi` or `hikiotoshi` for a merged-class bout, and spelling variants of the merged code (slash, hyphen, space, reversed, uppercase).
  - The oracle via both `gt.json` and `solve.sh` gives 1.

## Frontier runs

Offline, reasoning effort xhigh, on the submitted task:

| Model | Result | Errors (GT → answer) | Time |
|---|---|---|---|
| GPT-6.3 Astra (Codex CLI 0.180.0) | 25/30, reward 0 | b04 yorikiri→oshidashi, b09 yorikiri→oshidashi, b10 kotenage→hatakikomi_or_hikiotoshi, b17 yoritaoshi→oshitaoshi, b18 okuridashi→oshidashi | 454 s |
| Claude Opus 5.6 (Claude Code 2.1.332) | 28/30, reward 0 | b04 yorikiri→oshidashi, b18 okuridashi→yorikiri | 333 s |

The misses are visual: the belt grip is not seen (b04, b09, b17, answered as the push variant), the winner's rear position is not seen (b18), and an arm-lock is read as a pull-down (b10). Each cue is visible in the frames given in that bout's `review_note`.
