# Provenance and authoring notes: `sport-judo-waza-001`

## Task

The solver gets 30 silent clips. Each shows one throw that scored ippon at a 2026 IJF World Judo Tour event, as 1–3 shots (the live camera and/or broadcast replays) joined by 4 black frames. Scoreboards and name banners are masked. The solver must name the technique with one code from the closed 68-code Kodokan nage-waza vocabulary (`vocabulary.json`). The instruction gives the judogi colour of the scoring athlete (tori) for each clip.

- Reward is 1 only if all 30 codes are exactly right.
- The decisive skills are reading, in 2–8 s of broadcast video:
  - which of tori's legs attacks which of uke's legs, from inside or outside, and with what part of the leg (sole, calf, back of the thigh, inner thigh, shin, knee);
  - where tori's hips are relative to uke's (full hip load, hip past uke, no hip contact);
  - where tori's arms go (around the waist, around the neck, sleeve lifted overhead, lapel grip, between the legs);
  - who throws whom in a counter;
  - for sacrifice throws, how tori goes down (onto the back with a foot in the abdomen, sliding a leg behind uke's heels, lifting and arching back, rolling forward with uke's arm trapped).

## Sources

- **Video.** Nine "TOP IPPONS" compilations from the official IJF YouTube channel (International Judo Federation, `@judo`, UCeYa3QaP2n7I8SpGSqD-kUQ), one per event. `NOTICE` lists ID, title and upload date (2026-07-17 … 2026-12-25).
  - Each compilation shows a few dozen ippons of one event: the live broadcast shot of each throw, usually followed by 1–3 replays from other cameras, at normal speed or slow motion. They are cut from the IJF's own broadcast and contain the IJF's broadcast graphics (name banner) and the in-arena IJF scoreboards.
  - All are 1920×1080, 25 fps (YouTube format 399, AV1).
  - `scripts/download_video.sh` downloaded each video whole, video-only (audio was never fetched), with `yt-dlp`, no cookies and no account, each into its own new directory. Downloads were treated as untrusted: Python ran with `-I` and nothing downloaded was executed.
  - A tenth compilation (Ulaanbaatar Grand Slam 2026, `D9tWMNYsApE`) was downloaded and dropped: its shot segmentation failed and none of its throws reached review.
- **Labels.** The IJF results database (judobase). `scripts/fetch_judobase.py` fetched, without an account, the public API response `https://data.ijf.org/api/get_json?params[action]=contest.find&params[id_competition]=<id>&params[id_weight]=0&params[order_by]=cnum&params[limit]=0&params[part]=info,score_list,events` for each event. It lists every contest with its athletes, and for every score the scoring athlete, the score type, the contest time and the technique tag recorded by the IJF.

| Event | id_competition | Video | Clips |
|---|---|---|---|
| Dushanbe World Judo Masters 2026 | 3343 | `qZhkMSN1Hw0` | 7 |
| Tokyo Grand Slam 2026 | 3160 | `cVdYEG_V6Vo` | 3 |
| Zagreb Grand Prix 2026 | 3159 | `hN0rEMP73Dc` | 3 |
| Abu Dhabi Grand Slam 2026 | 3157 | `RXQdr5s1WO0` | 3 |
| Baku World Senior Championships 2026 (individuals) | 3151 | `cySVmg13Nek` | 5 |
| Hungary Grand Slam 2026 | 3155 | `9O9jJCZ_uvw` | 2 |
| Lausanne Grand Slam 2026 | 3225 | `aF5ad5iq6I8` | 1 |
| Lima Grand Prix 2026 | 3205 | `POwv-ddC_gE` | 3 |
| Qingdao Grand Prix 2026 | 3204 | `DWGYtHBKk8g` | 3 |

## Ground truth

- **Definition.** Each clip's answer is the technique tag that judobase records for that ippon score, lower-cased (all 17 recorded names are spelled exactly as the vocabulary codes). The answer is the scorer's technique; for a counter it is the counter (`o-soto-gaeshi`, `uchi-mata-sukashi`). The tags are the IJF's official record of each score, not a separate expert annotation.
- **Matching a throw to its contest** (`scripts/ocr_scan.py`, `match_ocr.py`, `candidates.py`, `index_judobase.py`):
  1. Each compilation was split into shots, and the in-arena scoreboard of every shot was OCRed (tesseract). Athlete names and country codes read from the board or the name banner were matched to the event's contests in judobase (edit distance).
  2. A candidate is a compilation segment matched to exactly one judobase contest that ended with an ippon from a nage-waza technique tag.
  3. Removed: contests with any cancel tag (score cancelled or changed on review), osaekomi, joint-lock and strangle scores, scores without a technique tag, and segments matched to several contests. Where a segment matched more than one score (6 cases), it was resolved by hand from the board's country codes and round, the scorer's judogi colour, the opponent's back patch, or because the scorer's other score in the segment was an osaekomi; the reason for every clip is in `selection_manifest.json` (field `resolution`).
  4. The scorer's colour was taken from judobase (white = first athlete) and confirmed on the footage.
- **Funnel.** 120 OCR matches → 58 throw candidates → 44 resolved to one contest and reviewed shot by shot (`evidence/throw_sheets` for the kept ones) → 39 after mask review → **30 after frame-by-frame technique verification**.
- **Technique verification.** Every kept throw was viewed frame by frame on contact sheets of the built clip (every 3rd frame) and on zoomed source frames around the moment of kuzushi and contact (every 2nd frame, `scripts/zoom.py`, `evidence/technique_zooms/`). A throw was kept only if the footage shows the features that separate the recorded technique from its neighbours; the feature seen is recorded per clip in `selection_manifest.json` (field `screening`).
- **Rejected at verification** (9):
  - Z05 (ko-uchi-gari): only the live shot was usable (the replay had a scoreboard behind the athletes) and it is motion-blurred; the inside reap of the heel is not discernible.
  - D07 (ippon-seoi-nage): live shot only, blurred; ippon-seoi-nage vs seoi-nage vs seoi-otoshi not decidable.
  - Z15 (sasae-tsurikomi-ashi): live shot from behind; the blocking foot is hidden by uke's body.
  - P07 (tani-otoshi): it looks like a lift and side fall; tani-otoshi vs ura-nage ambiguous.
  - L12 (o-uchi-gari): the replay's reap direction (inside vs outside) is ambiguous and the live shot is occluded by a mask.
  - A12: a scoreboard directly behind the athletes in the only usable shot.
  - Z14 (harai-goshi): decisive action not visible; in the replay the sweeping leg is hidden behind uke's legs, and the live shot is distant.
  - A11 (sasae-tsurikomi-ashi): decisive action not visible; the feet overlap at the moment of the block in every shot, so the blocking sole is not discernible.
  - A01 (hane-goshi): decisive action not visible; tori's leg is hidden behind uke in all three shots.
- **Rejected earlier** (selected list):
  - masks over the athletes in every usable shot: D12, A06, L11, P10;
  - other-mat scoreboard and a long name banner: L02;
  - the scorer's judogi colour inconsistent between judobase and footage: B08;
  - replay occluded by the referee: P11;
  - throw too small, far, blurred or uncertain: P06, D03, H09, H13, T06, L07, T10, L10, D10, P03, T03, D04;
  - cancel-tagged contests (6), throws with no replay at all (3), and all groundwork ippons.
- **Shots dropped inside kept clips:** D13's live shot (a mask over the athletes during the throw); A04's slow-motion replay (a scoreboard directly behind the athletes); L08's replay trimmed to end at source 239.40 s, before a scoreboard enters at the right edge.

### Per-throw provenance

| Clip | Code | Scorer | Event | Category, round | Contest code | id_event | Judobase |
|---|---|---|---|---|---|---|---|
| `c01` | `seoi-nage` | white | Baku World Senior Championships 2026 Individuals | M -81 kg, Round of 32 | `wc_sen2026_0001_m_0081_0039` | 840052 | https://judobase.ijf.org/#/competition/contest/wc_sen2026_0001_m_0081_0039 |
| `c02` | `o-soto-gaeshi` | blue | Abu Dhabi Grand Slam 2026 | W -63 kg, Quarter-Final | `gs_uae2026_0002_f_0063_0028` | 859764 | https://judobase.ijf.org/#/competition/contest/gs_uae2026_0002_f_0063_0028 |
| `c03` | `tani-otoshi` | blue | Dushanbe World Judo Masters 2026 | W -52 kg, Repechage | `masters_2026_0002_f_0052_0029` | 891123 | https://judobase.ijf.org/#/competition/contest/masters_2026_0002_f_0052_0029 |
| `c04` | `kata-guruma` | white | Zagreb Grand Prix 2026 | W -48 kg, Round of 32 | `gp_cro2026_0002_f_0048_0004` | 872356 | https://judobase.ijf.org/#/competition/contest/gp_cro2026_0002_f_0048_0004 |
| `c05` | `kata-guruma` | white | Tokyo Grand Slam 2026 | M -81 kg, Round of 16 | `gs_jpn2026_0001_m_0081_0017` | 887846 | https://judobase.ijf.org/#/competition/contest/gs_jpn2026_0001_m_0081_0017 |
| `c06` | `uchi-mata` | blue | Abu Dhabi Grand Slam 2026 | W -52 kg, Round of 32 | `gs_uae2026_0002_f_0052_0002` | 858026 | https://judobase.ijf.org/#/competition/contest/gs_uae2026_0002_f_0052_0002 |
| `c07` | `o-soto-gari` | blue | Zagreb Grand Prix 2026 | M -90 kg, Round of 64 | `gp_cro2026_0001_m_0090_0014` | 873922 | https://judobase.ijf.org/#/competition/contest/gp_cro2026_0001_m_0090_0014 |
| `c08` | `tai-otoshi` | white | Baku World Senior Championships 2026 Individuals | M -81 kg, Round of 64 | `wc_sen2026_0001_m_0081_0019` | 839871 | https://judobase.ijf.org/#/competition/contest/wc_sen2026_0001_m_0081_0019 |
| `c09` | `ura-nage` | white | Dushanbe World Judo Masters 2026 | W -70 kg, Round of 32 | `masters_2026_0002_f_0070_0010` | 891305 | https://judobase.ijf.org/#/competition/contest/masters_2026_0002_f_0070_0010 |
| `c10` | `o-soto-gaeshi` | blue | Dushanbe World Judo Masters 2026 | M +100 kg, Final | `masters_2026_0001_m_p100_0035` | 892500 | https://judobase.ijf.org/#/competition/contest/masters_2026_0001_m_p100_0035 |
| `c11` | `uchi-mata` | white | Dushanbe World Judo Masters 2026 | W -52 kg, Round of 16 | `masters_2026_0002_f_0052_0018` | 890950 | https://judobase.ijf.org/#/competition/contest/masters_2026_0002_f_0052_0018 |
| `c12` | `o-uchi-gari` | blue | Qingdao Grand Prix 2026 | W -63 kg, Round of 32 | `gp_chn2026_0002_f_0063_0015` | 789077 | https://judobase.ijf.org/#/competition/contest/gp_chn2026_0002_f_0063_0015 |
| `c13` | `o-goshi` | blue | Hungary Grand Slam 2026 | M +100 kg, Quarter-Final | `gs_hun2026_0001_m_p100_0060` | 827703 | https://judobase.ijf.org/#/competition/contest/gs_hun2026_0001_m_p100_0060 |
| `c14` | `o-soto-gari` | white | Tokyo Grand Slam 2026 | M +100 kg, Round of 32 | `gs_jpn2026_0001_m_p100_0008` | 886453 | https://judobase.ijf.org/#/competition/contest/gs_jpn2026_0001_m_p100_0008 |
| `c15` | `uchi-mata` | white | Dushanbe World Judo Masters 2026 | M -60 kg, Final | `masters_2026_0001_m_0060_0067` | 891166 | https://judobase.ijf.org/#/competition/contest/masters_2026_0001_m_0060_0067 |
| `c16` | `tomoe-nage` | white | Baku World Senior Championships 2026 Individuals | W -63 kg, Semi-Final | `wc_sen2026_0002_f_0063_0063` | 840275 | https://judobase.ijf.org/#/competition/contest/wc_sen2026_0002_f_0063_0063 |
| `c17` | `o-goshi` | white | Qingdao Grand Prix 2026 | W -63 kg, Round of 16 | `gp_chn2026_0002_f_0063_0019` | 789362 | https://judobase.ijf.org/#/competition/contest/gp_chn2026_0002_f_0063_0019 |
| `c18` | `uchi-mata` | blue | Dushanbe World Judo Masters 2026 | W -48 kg, Round of 16 | `masters_2026_0002_f_0048_0022` | 890894 | https://judobase.ijf.org/#/competition/contest/masters_2026_0002_f_0048_0022 |
| `c19` | `uchi-mata` | white | Baku World Senior Championships 2026 Individuals | M -66 kg, Round of 32 | `wc_sen2026_0001_m_0066_0035` | 839090 | https://judobase.ijf.org/#/competition/contest/wc_sen2026_0001_m_0066_0035 |
| `c20` | `koshi-guruma` | white | Lima Grand Prix 2026 | W -52 kg, Bronze | `gp_per2026_0002_f_0052_0033` | 811811 | https://judobase.ijf.org/#/competition/contest/gp_per2026_0002_f_0052_0033 |
| `c21` | `kata-guruma` | white | Baku World Senior Championships 2026 Individuals | M -100 kg, Round of 16 | `wc_sen2026_0001_m_0100_0049` | 841072 | https://judobase.ijf.org/#/competition/contest/wc_sen2026_0001_m_0100_0049 |
| `c22` | `uchi-mata-sukashi` | blue | Tokyo Grand Slam 2026 | M -81 kg, Round of 32 | `gs_jpn2026_0001_m_0081_0006` | 887712 | https://judobase.ijf.org/#/competition/contest/gs_jpn2026_0001_m_0081_0006 |
| `c23` | `sode-tsurikomi-goshi` | white | Ecole Mont-Olivet Lausanne Grand Slam 2026 - Switzerland | M -73 kg, Round of 64 | `gs_sui2026_0001_m_0073_0027` | 817539 | https://judobase.ijf.org/#/competition/contest/gs_sui2026_0001_m_0073_0027 |
| `c24` | `ashi-guruma` | white | Zagreb Grand Prix 2026 | W -57 kg, Round of 32 | `gp_cro2026_0002_f_0057_0014` | 872330 | https://judobase.ijf.org/#/competition/contest/gp_cro2026_0002_f_0057_0014 |
| `c25` | `uchi-mata` | blue | Abu Dhabi Grand Slam 2026 | M -73 kg, Quarter-Final | `gs_uae2026_0001_m_0073_0060` | 860019 | https://judobase.ijf.org/#/competition/contest/gs_uae2026_0001_m_0073_0060 |
| `c26` | `ko-soto-gari` | white | Lima Grand Prix 2026 | M +100 kg, Round of 16 | `gp_per2026_0001_m_p100_0017` | 812299 | https://judobase.ijf.org/#/competition/contest/gp_per2026_0001_m_p100_0017 |
| `c27` | `o-soto-gari` | white | Hungary Grand Slam 2026 | W -57 kg, Round of 32 | `gs_hun2026_0002_f_0057_0007` | 825017 | https://judobase.ijf.org/#/competition/contest/gs_hun2026_0002_f_0057_0007 |
| `c28` | `ura-nage` | blue | Dushanbe World Judo Masters 2026 | M -100 kg, Repechage | `masters_2026_0001_m_0100_0061` | 892394 | https://judobase.ijf.org/#/competition/contest/masters_2026_0001_m_0100_0061 |
| `c29` | `soto-makikomi` | white | Qingdao Grand Prix 2026 | W -78 kg, Round of 32 | `gp_chn2026_0002_f_0078_0039` | 791331 | https://judobase.ijf.org/#/competition/contest/gp_chn2026_0002_f_0078_0039 |
| `c30` | `kata-guruma` | blue | Lima Grand Prix 2026 | W -57 kg, Final | `gp_per2026_0002_f_0057_0035` | 811842 | https://judobase.ijf.org/#/competition/contest/gp_per2026_0002_f_0057_0035 |

`author_id` in `selection_manifest.json` maps each clip to the working ID used in the scripts, box logs and `evidence/technique_zooms/` (e.g. `c01` = B14).

## Clip construction (`scripts/make_spec_v2.py`, `scripts/build_clips.py`, `clip_spec.json`)

1. **Shots.** For each throw, the live shot and replays were located in the compilation (`segments.py`, `detail.py`, `locate.py`), then trimmed by hand on review sheets to start in gripping or the entry and end at or shortly after the landing. Shots whose masks would cover the athletes at the key moment were left out. The result: 17 clips with 2 shots, 3 with 3 shots, 10 with 1 shot (53 shots).
2. **Decoding.** Each shot is decoded from the 1080p source and scaled to 1280×720 (area filter). Shots are joined with 4 black frames.
3. **Masks** (opaque black, padded by 12 px; per-frame boxes logged in `evidence/boxlog/cNN_boxes.json`):
   - **Scoreboards, automatic.** The IJF scoreboard on the perimeter LED boards has a fixed design: a near-white row (white athlete) above a saturated blue row (blue athlete) and a dark band (round, weight, clock). `sb_detect.py` finds the blue row in every frame by colour (far more saturated than a blue judogi) and extends it to the whole block. Detections narrower than 7 % of the frame or in tracks shorter than 4 frames are dropped. Every run of detections is carried 12 frames past both ends, and the largest box of each board through the whole shot, by Lucas–Kanade tracking (`track_boxes.py`). A second detector OCRs every 3rd frame for the white athlete's country code or family name above a blue row, and adds a tracked board box there.
   - **Scoreboards, manual.** Boards the detectors missed (small, at the frame edge, blurred, or in a pan) were boxed by hand on gridded source frames (`gridframes.py`, `gridcrop.py`, `zoom.py`): keyframed boxes with linear interpolation in A09, D14, Q08, H03, Z13, P08 and A04; one tracked box (P08) and one fixed box (P08 replay).
   - **Name banners.** The IJF name banner (flag disc and name bar, lower left) appears for the first 0.3–2.8 s of 13 of the 20 live shots. It is covered by fixed boxes (bar: x 72–820, y 548–688; disc: x 72–205) from the shot start until it has faded, timed per shot on banner sheets (`banner_sheet.py`).
4. **Encoding.** Masked frames are piped as raw video to libx264 (CRF 27, preset slow, yuv420p, 25 fps) with `-an`; SEI NAL units removed (`filter_units=remove_types=6`); `-map_metadata -1`, bitexact flags, `+faststart`. Files are named `c01`–`c30` in shuffled order (`clip_map` in `clip_spec.json`).
   - 30 files, 4,032 frames, 161.3 s, 25.99 MiB.

## Leak checks (evidence in `evidence/`)

- **Audio:** none. Only the video stream was downloaded and `-an` was applied; `prescreen_media.py` reports 0 audio streams in all 30 files.
- **Metadata:** container tags are only the generic `major_brand`/`compatible_brands`, `handler_name=VideoHandler`, `vendor_id` and `encoder=Lavc libx264`; SEI (x264 settings string) removed; `strings` shows nothing else readable. File names are neutral (`c01`–`c30`).
- **Broadcast graphics.** The only broadcast graphic found over the selected shots is the IJF name banner at the start of live shots (flag disc, name and country), masked as described above; the selected replays carry none. Banner timing was set per live shot from crops of every frame (`evidence/manual_masks/banners_*.jpg`, `ban*.jpg`).
- **Automated OCR check** (`scripts/leak_check.py`, `evidence/leak_check/`). Every 2nd frame of every final clip (2,023 frames) was OCRed with tesseract at 1× and 1.5×. Words were matched against the family and given names (≥ 4 letters, edit distance ≤ 1 for ≥ 6 letters) and country codes of all athletes in the 44 reviewed contests, score words (IPPON, WAZA, SHIDO, OSAEKOMI, …), round words (FINAL, SEMI, BRONZE, REPECHAGE, …), every part (≥ 4 letters) of the 68 technique codes, contest-clock patterns (m:ss) and weight classes. Every hit is cut out in `crops.jpg`.
  - Final result: 63 hits in 10 clips, all reviewed: athletes' back patches (ROU, HUN, PER with the family name above), the host-nation sign "AZE" in Baku (c19), the "CRO" logo of the Zagreb mat surround (c24), the "ZAGREB" venue banner read as "GRE" (c04), a referee's badge (c05), and OCR noise ("KOS" in the crowd, "emma", "omar", "Kone" in a sponsor board). **No scoreboard, clock, score, round, technique or name-banner text remains.**
  - The same check on an earlier build (`hits_prefix_build_v2.json`, author IDs) found scoreboards the detectors had missed in H03, P08 (×2) and Z13 (and in A11, a throw later rejected at verification). They were boxed by hand (keyframed/fixed boxes above). L08's replay was trimmed for a board at the edge. A04's replay 1 has a floor-standing scoreboard monitor washed out by glare, which neither detector nor the OCR check reads; it was found on full-resolution frames and boxed by hand with keys every 0.08–0.48 s (`evidence/manual_masks/A04*.jpg`, the masked frames in `A04_check.jpg`).
- **Visual review.** Contact sheets (every 5th frame) of every clip of the pre-final build were reviewed for unmasked boards, banners and masks over the athletes; this is where the L08 board, the D13 live-shot occlusion and the mask positions near athletes (D09, L08, Z13) were found. After the last mask changes, the changed clips (H03, Z13, P08, L08, A04) were reviewed again at every 3rd frame and on zoomed frames, and final sheets were spot-checked. The top band and full frames of Z02, A04 and A07 were also checked at full resolution for monitors and boards outside the perimeter LEDs. `evidence/throw_sheets/cNN.jpg` tiles every 3rd frame of each final clip.
- **Not masked:** judogi back patches and venue banners, which are part of the athletes' clothing and the arena and do not name the technique.

## Composition

| Code | Clips | Notes |
|---|---|---|
| `uchi-mata` | 6 | 3 men, 3 women |
| `kata-guruma` | 4 | 2 men, 2 women |
| `o-soto-gari` | 3 | |
| `o-soto-gaeshi` | 2 | counters to o-soto-gari, scorer blue in both |
| `o-goshi` | 2 | |
| `ura-nage` | 2 | |
| `uchi-mata-sukashi`, `o-uchi-gari`, `ko-soto-gari`, `seoi-nage`, `sode-tsurikomi-goshi`, `koshi-guruma`, `tomoe-nage`, `tani-otoshi`, `tai-otoshi`, `ashi-guruma`, `soto-makikomi` | 1 each | |

- 17 distinct codes in 30 clips; the largest class is 6/30 = 20 %.
- 15 men's and 15 women's throws, 13 weight categories (W −48 to M +100), rounds from the round of 64 to finals.
- Scorer white in 18 clips, blue in 12.
- 29 different scoring athletes. Laura FAZLIU (KOS, W −63) scores in two clips, c02 (o-soto-gaeshi) and c17 (o-goshi), with different opponents.
- Kodokan groups: te-waza 7, koshi-waza 4, ashi-waza 14, ma-sutemi-waza 3, yoko-sutemi-waza 2.

## Baselines (`baselines.json`, `scripts/baselines.py`)

No baseline looks at the video. The prior is the technique distribution of all 5,294 official nage-waza scores in judobase from 13 other IJF events (Grand Slams Paris, Tashkent, Tbilisi, Dushanbe and Qazaqstan Barysy and Grand Prix Upper Austria in 2025 and 2026, plus Baku Grand Slam 2025; the nine source events are excluded).

| Method | Throws correct (/30) | All 30 |
|---|---|---|
| Uniform over 68 codes | 0.44 expected (1.47 %) | 10⁻⁵⁵ |
| Majority code of the answer (`uchi-mata`, oracle knowledge) | 6 (20 %) | 0 |
| Prior argmax (`o-uchi-gari`) | 1 (3.3 %) | 0 |
| Sample from the prior | 1.2 expected (3.9 %) | 10⁻⁴⁷ |

- Prior top 5: o-uchi-gari 9.8 %, seoi-nage 9.1 %, uchi-mata 7.6 %, ko-uchi-gari 6.7 %, ko-soto-gari 5.0 %. Every GT code has non-zero prior.
- Per-throw chance is below 5 % for every prior-only method except the oracle-majority diagnostic.

## Solvability Reason

Each clip shows the whole throw, usually from two or more camera angles, at 1280×720 and the native 25 fps; slow-motion replays give 2–4× more frames of the contact phase. The instruction names the scoring athlete's colour, so tori and uke are known. Per confusable group:

- **Uchi-mata vs harai-goshi vs hane-goshi** (c06, c11, c15, c18, c19, c25). All three are forward hip-and-leg throws with tori turned in. In uchi-mata tori's leg rises between uke's legs and lifts uke's inner thigh, so uke's legs split and uke rotates over head-first. In harai-goshi tori's hip is in contact and the straight leg sweeps uke's legs together from the outside (the back of tori's thigh against the front of uke's). In hane-goshi tori's knee is bent and the shin and inner thigh lift uke's near leg from the side, with hip contact. The replays show the attacking leg's path and the split or closed legs of uke.
- **O-soto-gari vs o-uchi-gari vs ko-soto-gari** (c07, c14, c27 / c12 / c26). All three are rear reaps with uke falling backward. O-soto-gari is a big reap from outside with tori's leg behind uke's near leg at thigh or calf height and tori stepping beside uke; o-uchi-gari hooks uke's leg from inside, between uke's legs; ko-soto-gari reaps uke's heel from outside with the sole of the foot, low and close to the mat. Which leg is inside or outside of which, and at what height, is visible in the live shot and in the replays.
- **O-soto-gari vs o-soto-gaeshi** (c07, c14, c27 / c02, c10). In both, an outside reap throws the opponent backward; the difference is who attacked first. In o-soto-gaeshi the opponent of the scorer starts the o-soto attack and the scorer, standing on the reaped leg, counter-reaps it. Because the instruction names the scorer's colour, the solver must see that the other athlete initiated the reap; the live shot and replays both show the initial attack before the reversal.
- **Uchi-mata vs uchi-mata-sukashi** (c22). In sukashi the opponent attacks uchi-mata, the scorer opens the leg so the attacking leg passes through empty space, and the scorer throws the attacker forward. The empty sweep and the scorer being the attacked athlete separate it from uchi-mata.
- **Seoi-nage vs sode-tsurikomi-goshi** (c01 / c23). Both are turn-in forward throws. In seoi-nage (morote grip) tori's back loads uke over the shoulder with both hands on lapel and sleeve, no elbow hooked under uke's armpit (ippon-seoi-nage) and no knee drop; in sode-tsurikomi-goshi tori lifts uke's sleeve high above the head and turns the hips under uke, with no shoulder load. The raised sleeve arm is the decisive cue and is visible in the replays.
- **O-goshi vs koshi-guruma** (c13, c17 / c20). Both are full hip throws. In o-goshi tori's arm goes around uke's waist or back; in koshi-guruma it goes around uke's neck and tori's hip goes past uke's so uke wheels over. The arm position is visible in the live shot and replays.
- **Kata-guruma vs sukui-nage** (c04, c05, c21, c30). In kata-guruma tori drops under uke and carries uke across both shoulders, one arm between uke's legs, before wheeling them over; in sukui-nage tori scoops uke's legs from in front or behind without the shoulder carry. The shoulder carry is visible in every shot.
- **Tani-otoshi vs ura-nage** (c03 / c09, c28). Both are rear sacrifices. In tani-otoshi tori slides a leg behind both of uke's heels and drops beside uke with no lift; in ura-nage tori clasps uke's body, lifts and arches backward, and uke goes over tori's shoulder. Whether uke leaves the mat before the fall decides it.
- **Tomoe-nage vs sumi-gaeshi** (c16). Both are rear sacrifices with uke thrown over tori's head. In tomoe-nage tori's foot is planted on uke's abdomen; in sumi-gaeshi tori's shin or instep lifts the inside of uke's thigh. The slow replay shows the sole on the abdomen.
- **Tai-otoshi vs seoi-otoshi** (c08). In tai-otoshi tori's leg is extended across the front of uke's shin and uke is pulled over it with no hip or shoulder contact; seoi-otoshi drops to the knees with a shoulder load. The close replay shows the straight blocking leg and no shoulder load.
- **Ashi-guruma vs o-guruma vs harai-goshi** (c24). All three have tori's straight leg extended across uke. In ashi-guruma it is across uke's knee, in o-guruma across the upper thigh or hip, and in harai-goshi it sweeps rather than blocks. The low replay shows the leg at knee height.
- **Soto-makikomi vs harai-makikomi** (c29). Both wrap uke's arm and roll forward; harai-makikomi adds a sweeping leg. The replay shows tori falling forward with uke's arm trapped and no sweep.

The answer is unique because each clip holds exactly one throw (the scoring one), the scorer's colour is given, candidates whose recorded technique the footage did not clearly support were dropped, and the vocabulary is the complete official nage-waza list, so no throw falls outside it.

## Checks run (2026-12-29)

- `validate_tasks.py`: PASSED, 0 errors and 0 warnings, both standalone and with the task inside a copy of the VLE repo's `tasks/` (123 tasks, 0 warnings).
- `prescreen_media.py`: 30 videos, 26.01 MiB with `vocabulary.json`, 1280×720, 25 fps, 0 audio streams; prompt audit OK (`no-label-series`, no example-leak lines, 0 periodic series).
- `audit_prompt_examples.py`: 0 matching examples, 0 periodic series. The only JSON example in the instruction uses placeholders.
- Oracle (`solution/solve.sh` and `gt.json`) scores 1. No answer file scores 0. Both exit 0.
- `scripts/test_malformed.py`: all 66 malformed or adversarial answers give reward 0 with exit 0, including: missing/empty/whitespace/invalid/trailing-garbage files; list, null, string and nested roots; the gt.json structure itself; missing, extra, duplicate, whitespace-colliding, uppercase or unpadded keys; array, null, empty, object, integer and boolean values; capitalised names, upper-case, padded, underscored, spaced or unhyphenated codes; groundwork codes (`juji-gatame`, `kesa-gatame`) and a partial name (`seoi`); NaN/Infinity/float tokens; UTF-16 and Latin-1 files; oversize, directory and symlink answers; deep nesting; two clips swapped; all-majority; one wrong clip; and 19 near misses on the confusable pairs (o-soto-gari↔o-uchi-gari/o-soto-gaeshi, o-uchi-gari→ko-uchi-gari, ko-soto-gari→ko-soto-gake/o-soto-gari, uchi-mata→harai-goshi/hane-goshi, sukashi→uchi-mata, seoi-nage→ippon-seoi-nage, sode-tsurikomi-goshi→seoi-nage, o-goshi↔koshi-guruma, o-goshi→tsuri-goshi, tomoe-nage→sumi-gaeshi, ura-nage↔tani-otoshi, ashi-guruma→o-guruma, tai-otoshi→seoi-otoshi, soto-makikomi→harai-makikomi, kata-guruma→sukui-nage).
- `ffprobe`: no audio stream and no identifying tags in any clip (see Leak checks).
