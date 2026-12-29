# Provenance and authoring notes: `sport-skating-jumps-001`

## Task

The solver gets 30 silent, graphics-masked broadcast clips: the six jump elements of each of five senior singles free skates, in program order. It must list every jump of every element, in order, with type and revolution count.

- The answer has 30 arrays and 48 jump codes in total.
- Reward is 1 only if all 30 arrays are exactly right.
- The decisive skills are rotation counting (single to quad; 2A vs 3A), take-off identification (Lutz vs flip, Salchow vs loop, toe loop) and counting the jumps inside each combination or sequence, all from 25 fps broadcast footage.

## Sources

The videos are full-session VODs from the ISU's official YouTube channel, **Skating ISU** (`@SkatingISU`, channel ID `UCVZpqbnDjHyScSYGFPMUtYA`). All carry the standard YouTube licence and were originally live streams.

| Prog. | Skater (authoring only) | Disc. | Event (protocol key) | FS rank | Video | Upload | Section used (s) |
|---|---|---|---|---|---|---|---|
| p1 | Andreas NORDEBACK (SWE) | Men | GP Finlandia, Helsinki (`gpfin2026_M`) | 3 | [QwcwU0NdvaY](https://www.youtube.com/watch?v=QwcwU0NdvaY) | 2026-11-21 | 5345–5645 |
| p2 | Sofia SAMODELKINA (KAZ) | Women | Skate Canada, Kelowna (`gpcan2026_W`) | 5 | [8tTr4SA3UIo](https://www.youtube.com/watch?v=8tTr4SA3UIo) | 2026-11-01 | 4925–5225 |
| p3 | Rio NAKATA (JPN) | Men | NHK Trophy, Tokyo (`gpjpn2026_M`) | 3 | [Yq6iTM7VwMg](https://www.youtube.com/watch?v=Yq6iTM7VwMg) | 2026-11-28 | 1718–2018 |
| p4 | Niina PETROKINA (EST) | Women | GP Finlandia, Helsinki (`gpfin2026_W`) | 2 | [3lVqLrXDbd0](https://www.youtube.com/watch?v=3lVqLrXDbd0) | 2026-11-21 | 5788–6195 |
| p5 | Jacob SANCHEZ (USA) | Men | Cup of China, Shenzhen (`gpchn2026_M`) | 11 | [M20QzKpPhP8](https://www.youtube.com/watch?v=M20QzKpPhP8) | 2026-11-08 | 1592–1892 |

- **Video titles**, as published, have the form "Men Free Skating | ISU Figure Skating Grand Prix | Helsinki 2026".
- **Per-element windows:** `selection_manifest.json` gives each window both in section seconds and in absolute VOD seconds, plus the protocol URLs. `clip_spec.json` is the build input.
- **Protocols:** the official "Judges Details per Skater" PDFs, at `https://www.isuresults.com/results/season2627/<event>/FSK{M|W}SINGLES-----------FNL-000100--_JudgesDetailsperSkater.pdf`. All 14 Grand Prix and Final free-skate protocols were downloaded and parsed (`parse_protocols.py`): 143 programs.
- **Download:** `yt-dlp --download-sections`, format itag 137 (1080p H.264, video-only, so audio was never fetched), with no cookies and no account. All downloaded files were treated as untrusted: Python ran with `-I`, and nothing downloaded was executed.

## Ground truth

- **Definition.** For every element, the GT is the technical panel's printed call with two changes:
  - the components are split on `+`;
  - the `SEQ`, `COMBO`, `REP` and `x` markers are dropped.
  - The Euler, printed `Eu` with no digit in 2026/27 protocols, becomes `1Eu`.
- **Clean-call rule.** A program was eligible only if all six of its jump elements are free of:
  - any rotation mark (`q`, `<`, `<<`);
  - any edge mark (`e`, `!`);
  - any invalid-element mark (`*`);
  - any other info-column mark.
  - It also needed zero falls and zero deductions. 31 of the 143 programs qualify. All five chosen programs show "Deductions: 0.00" and no marks at all, so every called jump was judged fully rotated with a clear take-off edge.
- **Falls.** Programs with a fall were excluded outright. A fall does not change the call, since the jump is called as rotated and marked `F`, but this keeps the visual meaning of "landed jump" unambiguous. The instructions state that no jump in the set is a fall.
- **Euler.** The Euler is a listed one-revolution jump in the call, so it is part of the answer, as `1Eu`. The instructions define it and say it only occurs between two other jumps of the same element.
  - In these 2026/27 protocols the Euler adds no base value (for example `3A+Eu+3S` has base value 12.3 = 8.0 + 4.3). This does not affect the call.
- **Popped jumps** are called as performed: p5 has `2S`, `2Lo` and `1A`, and p3 has `1A` as the first jump of a four-jump sequence. The instructions state this convention.
- **Cross-check.** The element order in the video was confirmed against the protocol using the broadcast's own TECHNICAL SCORE panel, *before* masking. That panel prints each element's code a few seconds after the element; `find_caption_changes.py` locates those caption changes, and the panel itself is masked in the clips. Element order, count per program and jump counts per element all match the protocol for all five programs.

## Clip construction

1. **Native frame rate.**
   - The VODs are 30 fps containers carrying 25p content: one duplicated frame in every six (`frame_diffs.py`). No 50/60 fps official source exists; other uploads of these events are also 25 fps.
   - The 25 fps content was restored with `decimate=cycle=6,setpts=N/25/TB`, after a 2 s pre-roll so the decimation phase settles.
   - No exact duplicate frames remain in any clip (minimum mean absolute consecutive-frame difference 0.73 grey levels, threshold 0.5). The few low-difference runs are camera holds after cuts, not periodic duplicates.
2. **Element timing.**
   - Caption-change times located each element.
   - Contact sheets at 0.2 s steps (`element_sheets.sh`, `contact_sheet.py`) located take-off and landing.
   - Window: from the approach, typically about 3–4 s before the first take-off, to 0.4–2 s after the last landing.
   - Windows were adjusted to keep out moves that are not listed:
     - p5_e4 starts after a non-rotating tuck hop at about section 170.5 s;
     - p5_e1 starts after a small hop at about 45.3 s;
     - p5_e5 ends 0.4 s after the 3T landing, before a half-revolution hop at about 189.9 s.
   - Windows also contain non-jump moves that are deliberately left in, as the instructions allow: a spiral in p4_e3 and an arabesque in p5_e3.
3. **Masks.**
   - The ISU graphics package is the same at all four events:
     - top left: the TES bar and the TECHNICAL SCORE panel, which prints element name, base value and GOE (a direct leak);
     - bottom right: the program clock.
   - Fixed black boxes cover them in every frame, in 1080p coordinates `[0,0,560,270]` and `[1660,920,220,110]` (in 720p, `[0,0,373,180]` and `[1107,613,147,73]`, measured on the output).
   - The name/nation banner and the PLANNED ELEMENTS list appear only before the program, and the score banners only after it. Both are outside all windows.
4. **Replays excluded.** Slow-motion replays after the program carry no captions and could have been kept. They were left out because:
   - they cover only some jumps;
   - mapping them to elements would need non-visual information;
   - they would push the asset budget past 30 MiB.
   - The live feed is the panel's primary evidence too. The instructions say "not replays".
5. **Encoding.** Each clip goes through these steps:
   - trimmed and masked;
   - scaled with Lanczos to 1280×720;
   - encoded with libx264 (CRF 28, preset slow, yuv420p, 25 fps), with `-an -sn -dn`;
   - SEI NAL units removed (`filter_units=remove_types=6`);
   - `-map_metadata -1`, bitexact flags;
   - written as neutral file names `clips/pN/eK.mp4`.
   - The only container tags left are the generic brand tags and `encoder=Lavc libx264`.
   - 30 files, 26.62 MiB (`build_clips.py`).

## Leak checks (evidence in `evidence/`)

- **Audio:** none. The source was video-only and `-an` was applied. `validate_tasks.py` and `prescreen_media.py` both report 0 audio streams.
- **Metadata:** no source ID, title or URL in any file. The validator checks this, and `strings` finds only "Lavc libx264".
- **Overlays, visual.** `overlay_check_p1..p5.jpg` tile every clip every 0.4 s (571 frames, every 10th frame). All were reviewed: no broadcast text survives.
- **Mask edges.** `mask_regions_topleft.jpg` and `mask_regions_bottomright.jpg` zoom the area around both masks, at two frames per clip. No panel, digit or clock pixels leak past the mask edges. The text seen there is rink-board advertising.
- **Overlays, automated, every frame.** `static_overlay_check.py` decodes all 5,596 frames and flags textured pixels that stay fixed to the frame over any 1 s window while the camera moves. That is the signature of a broadcast graphic. Results are in `static_overlay_check.json`.
  - Every flagged blob, at most 268 px at 480×270, was inspected.
  - All are thin horizontal rink-board edges or board advertising that stays put during horizontal pans. None is a graphic.
- **Remaining scene information.** Rink boards show venue names (Kelowna, Helsinki, NHK/KOSÉ sponsors), and skaters are recognisable (public broadcast). The performances are from Oct–Nov 2026.

## Composition

- **Programs:** 5 programs (3 men, 2 women) from 4 events.
- **Elements:** 30 elements:
  - 20 solo jumps;
  - 5 two-jump combinations;
  - 2 three-jump sequences or combinations;
  - 3 four-jump sequences with an Euler.
- **Jumps:** 48 in total:
  - 3F ×7, 3Lz ×6, 2A ×6, 3T ×5, 3S ×5, 1Eu ×4;
  - 4T ×3, 3A ×3, 3Lo ×3, 1A ×2;
  - 4Lo, 4S, 2S, 2Lo ×1 each.
- **Contrast cases:**
  - Lutz vs flip: 13 jumps, all at the triple level;
  - Salchow vs loop: 4S/4Lo in the same program, plus 3S/3Lo and 2S/2Lo;
  - quad vs triple: 5 quads and 29 triples;
  - 1A/2A/3A;
  - popped jumps.

## Baselines (`baselines.json`, `scripts/baselines.py`)

The reference corpus is the other 138 free skates of the 2026/27 Grand Prix and Final (70 men, 68 women). Each method uses the corpus of its own discipline.

| Method | Elements exact (/30) | Jumps exact (/48) | All 30 |
|---|---|---|---|
| A: slot prior (modal element at slot k) | 10 | 14 | 0 |
| A2: modal six-element layout | 9 | 19 | 0 |
| B: count-aware slot prior (given the **true** jump count per element) | 12 | 30 | 0 |
| C: diagnostic, **true rotations** given, type from prior | 11 | 29 | 0 |
| D: diagnostic, **true types** given, rotations from prior | 24 | 42 | 0 |
| Uniform chance over 25 codes, even with true counts | — | — | 25⁻⁴⁸ ≈ 10⁻⁶⁷ |

Notes:

- **C vs D.** C shows that the type is the main information. D shows that rotation counting still decides 6 elements: the quads of p1/p3, the 2A/3A cases and the pops of p5.
- **Video heuristics.** No pretrained model is available in the solver image. B is an upper bound for a classical vision heuristic that counts the jumps per element perfectly and fills in the rest from the prior.
- **Frontier runs** (xhigh, offline): GPT-6.3 27/30 and 30/30, Opus 5.6 18/30.

## Solvability Reason

Each element's identity is fully determined by visible motion in the clip. The number of jumps in the element is the number of separate take-off and landing events. Each jump's type follows from the take-off:
- forward take-off for the Axel;
- for backward take-offs, whether the free leg's toe pick strikes the ice (toe loop, flip, Lutz) or not (Salchow, loop), and from which foot;
- the edge (inside or outside), which also shows in the entry: a forward-to-backward turn straight into a flip or Salchow, versus a long backward-outside glide into a Lutz, or a loop taken off the landing foot.

The revolution count follows from the airtime and from tracking the body's orientation frame by frame:
- a quad has about 0.65 s of airtime, about 16 frames at 25 fps, which is about 4 frames per revolution, within the sampling limit;
- an Axel lands after an extra half revolution;
- every jump in the set was judged fully rotated, so there are no partial revolutions to adjudicate.

The answer is unique because the GT is the official technical-panel call, and only programs with zero marks of any kind, no falls and no deductions were used. The instructions state the code grammar, the Axel and Euler conventions, the popped-jump convention, that moves of less than one revolution are excluded, and that each clip holds exactly one element in program order.

## Checks run (2026-12-28)

- `validate_tasks.py`: PASSED, 0 errors and 0 warnings, both standalone and with the task inside a `tasks/` checkout.
- `prescreen_media.py`: OK. 30 videos, 26.62 MiB, 1280×720, 25 fps, 0 audio streams.
- `audit_prompt_examples.py`: 0 matching examples, 0 periodic series.
- Oracle (`solution/solve.sh` and `gt.json`) scores 1. No answer file scores 0. Both exit 0.
- `scripts/test_malformed.py`: all 50 malformed or adversarial answers give reward 0 with exit 0. They include:
  - string or `+`-joined values; an `Eu` without its digit; a `SEQ` suffix; a `<` mark;
  - lowercase `lo`; `5T`; NaN/Infinity/float tokens; UTF-16; oversize, symlink or directory answers;
  - Lutz/flip swapped; one Lutz called a flip; Euler dropped; a quad called a triple; 3A called 2A; a popped jump called as a triple; Salchow called a loop; reversed combination order;
  - all triple Lutzes with the true counts.
